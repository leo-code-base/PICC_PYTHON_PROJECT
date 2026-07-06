from __future__ import annotations

from typing import Any

import requests


def assert_response(case: dict[str, Any], response: requests.Response) -> None:
    expect = case.get("expect") or {}
    if not isinstance(expect, dict):
        raise AssertionError(f"expect必须是dict，当前值: {expect!r}")

    expected_status = int(expect.get("status_code", 200))
    assert response.status_code == expected_status, _failure_context(
        case,
        response,
        f"状态码断言失败：预期 {expected_status}，实际 {response.status_code}",
    )

    if "contains_text" in expect:
        text = str(expect["contains_text"])
        assert text in response.text, _failure_context(case, response, f"响应文本未包含: {text}")

    if any(key in expect for key in ("contains_keys", "json_equals", "json_paths")):
        body = _json(response, case)
        for key in expect.get("contains_keys", []):
            assert key in body, _failure_context(case, response, f"响应JSON缺少顶层字段: {key}")
        for key, value in (expect.get("json_equals") or {}).items():
            actual = _get_path(body, key)
            assert actual == value, _failure_context(
                case,
                response,
                f"JSON字段断言失败：{key} 预期 {value!r}，实际 {actual!r}",
            )
        for key in expect.get("json_paths", []):
            actual = _get_path(body, key)
            assert actual is not None, _failure_context(case, response, f"JSON路径不存在: {key}")


def _json(response: requests.Response, case: dict[str, Any]) -> Any:
    try:
        return response.json()
    except ValueError as exc:
        raise AssertionError(_failure_context(case, response, "响应不是合法JSON")) from exc


def _get_path(body: Any, path: str) -> Any:
    current = body
    for part in str(path).split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
            continue
        if isinstance(current, list) and part.isdigit():
            index = int(part)
            if 0 <= index < len(current):
                current = current[index]
                continue
        return None
    return current


def _failure_context(case: dict[str, Any], response: requests.Response, message: str) -> str:
    return (
        f"{message}\n"
        f"case_id: {case.get('id')}\n"
        f"title: {case.get('title')}\n"
        f"path: {case.get('path')}\n"
        f"status_code: {response.status_code}\n"
        f"response: {response.text[:2000]}"
    )

