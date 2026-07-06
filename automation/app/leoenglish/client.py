from __future__ import annotations

import json
from typing import Any
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from automation.app.leoenglish.config import LeoEnglishConfig
from automation.app.leoenglish.response_store import save_response
from automation.app.reporting.allure_adapter import AllureAdapter


class LeoEnglishClient:
    def __init__(self, config: LeoEnglishConfig, allure_on: bool = True):
        self.config = config
        self.session = requests.Session()
        retry = Retry(
            total=0,
            connect=0,
            read=0,
            status=0,
            allowed_methods=frozenset(["GET", "POST", "PUT", "DELETE", "PATCH"]),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(pool_connections=20, pool_maxsize=50, max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.allure = AllureAdapter(enable=allure_on, attach_on_pass=False)

    def url(self, path: str) -> str:
        base = self.config.base_url.rstrip("/") + "/"
        return urljoin(base, path.lstrip("/"))

    def request_case(self, case: dict[str, Any]) -> requests.Response:
        method = str(case.get("method", "get")).lower()
        content_type = str(case.get("contentType", "json")).lower()
        path = str(case.get("path", ""))
        url = self.url(path)
        headers = _parse_mapping(case.get("header"))
        payload = _parse_value(case.get("value"), default={})
        allow_redirects = bool(case.get("allow_redirects", self.config.follow_redirects))
        title = case.get("title") or case.get("id") or path

        with self.allure.step(f"LeoEnglish接口请求: {title}"):
            request_info = {
                "method": method.upper(),
                "url": url,
                "contentType": content_type,
                "headers": headers,
                "payload": payload,
                "allow_redirects": allow_redirects,
            }
            self.allure.attach_json(
                "请求信息",
                request_info,
            )
            response = self._send(method, url, headers, payload, content_type, allow_redirects)
            result_path = save_response(case, response, request_info)
            self.allure.attach_json(
                "响应信息",
                {
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "body": response_text_or_json(response),
                    "saved_to": str(result_path),
                },
            )
            return response

    def login_mini(self, username: str, password: str) -> requests.Response:
        return self._send(
            "post",
            self.url("/api/mini/login"),
            {},
            {"username": username, "password": password},
            "json",
            False,
        )

    def login_admin(self, username: str, password: str) -> requests.Response:
        return self._send(
            "post",
            self.url("/admin/login"),
            {},
            {"username": username, "password": password},
            "form",
            False,
        )

    def _send(
        self,
        method: str,
        url: str,
        headers: dict[str, Any],
        payload: Any,
        content_type: str,
        allow_redirects: bool,
    ) -> requests.Response:
        kwargs = {
            "headers": headers,
            "timeout": self.config.timeout,
            "allow_redirects": allow_redirects,
        }
        if method == "get":
            kwargs["params"] = payload if isinstance(payload, dict) else None
        elif content_type == "form":
            kwargs["data"] = payload
        else:
            kwargs["json"] = payload
        return self.session.request(method=method.upper(), url=url, **kwargs)


def _parse_mapping(value: Any) -> dict[str, Any]:
    parsed = _parse_value(value, default={})
    if parsed in ("", None):
        return {}
    if not isinstance(parsed, dict):
        raise ValueError(f"header字段必须是dict，当前值: {parsed!r}")
    return parsed


def _parse_value(value: Any, default: Any = None) -> Any:
    if default is None:
        default = {}
    if value in (None, ""):
        return default
    if isinstance(value, (dict, list, int, float, bool)):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return default
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text
    return value


def response_text_or_json(response: requests.Response) -> Any:
    try:
        return response.json()
    except ValueError:
        return response.text[:5000]
