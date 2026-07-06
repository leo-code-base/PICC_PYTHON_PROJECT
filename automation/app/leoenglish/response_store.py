from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests


RESPONSE_ROOT = Path(__file__).resolve().parents[2] / "test_response" / "LeoEnglish"
RUNTIME_CONTEXT = RESPONSE_ROOT / "runtime_context.json"
SENSITIVE_KEYS = {"password", "passwd", "secret", "token", "authorization", "cookie", "set-cookie"}


def save_response(
    case: dict[str, Any],
    response: requests.Response,
    request_info: dict[str, Any],
) -> Path:
    module = _safe_name(str(case.get("module") or case.get("name") or "uncategorized"))
    module_dir = RESPONSE_ROOT / module
    module_dir.mkdir(parents=True, exist_ok=True)

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    case_id = _safe_name(str(case.get("id") or case.get("title") or "case"))
    method = _safe_name(str(request_info.get("method") or case.get("method") or "request").lower())
    path_name = _safe_name(urlparse(str(request_info.get("url", ""))).path.strip("/") or "root")
    file_path = module_dir / f"{stamp}_{case_id}_{method}_{path_name}.json"

    payload = {
        "created_at": created_at,
        "case_id": case.get("id"),
        "title": case.get("title"),
        "module": module,
        "request": _mask(request_info),
        "response": {
            "status_code": response.status_code,
            "url": response.url,
            "headers": _mask(dict(response.headers)),
            "cookies": _mask(response.cookies.get_dict()),
            "body": _mask(_response_body(response)),
        },
    }
    _write_json(file_path, payload)

    latest_path = module_dir / f"latest_{case_id}.json"
    _write_json(latest_path, payload)
    _extract_context(case, response)
    return file_path


def read_runtime_context() -> dict[str, Any]:
    if not RUNTIME_CONTEXT.exists():
        return {}
    with open(RUNTIME_CONTEXT, "r", encoding="utf-8") as f:
        return json.load(f)


def update_runtime_context(values: dict[str, Any]) -> None:
    RESPONSE_ROOT.mkdir(parents=True, exist_ok=True)
    data = read_runtime_context()
    data.update(values)
    _write_json(RUNTIME_CONTEXT, data)


def _extract_context(case: dict[str, Any], response: requests.Response) -> None:
    extract = case.get("extract") or {}
    if not isinstance(extract, dict):
        return
    try:
        body = response.json()
    except ValueError:
        return

    values = {}
    for context_key, json_path in extract.items():
        value = _get_path(body, str(json_path))
        if value is not None:
            values[str(context_key)] = value
    if values:
        update_runtime_context(values)


def _response_body(response: requests.Response) -> Any:
    try:
        return response.json()
    except ValueError:
        return response.text[:5000]


def _get_path(body: Any, path: str) -> Any:
    current = body
    for part in path.split("."):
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


def _mask(value: Any) -> Any:
    if isinstance(value, dict):
        masked = {}
        for key, item in value.items():
            if str(key).lower() in SENSITIVE_KEYS:
                masked[key] = "***"
            else:
                masked[key] = _mask(item)
        return masked
    if isinstance(value, list):
        return [_mask(item) for item in value]
    return value


def _safe_name(value: str) -> str:
    value = value.strip().replace("/", "_")
    value = re.sub(r"[^0-9A-Za-z_.-]+", "_", value)
    return value.strip("_") or "item"


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)

