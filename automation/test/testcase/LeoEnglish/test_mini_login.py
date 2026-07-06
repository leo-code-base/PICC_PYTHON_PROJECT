from __future__ import annotations

import pytest

from automation.app.leoenglish.assertions import assert_response
from automation.app.leoenglish.case_loader import load_cases


INVALID_LOGIN_CASE = next(case for case in load_cases("leoenglish_mini.json") if case["id"] == "mini_002")


@pytest.mark.api
def test_api_mini_login_bad_password(leo_client):
    response = leo_client.request_case(INVALID_LOGIN_CASE)
    assert_response(INVALID_LOGIN_CASE, response)


@pytest.mark.api
def test_api_mini_login_success_when_account_configured(leo_config, leo_client):
    if not leo_config.username or not leo_config.password:
        pytest.skip("未配置 LEOENGLISH_USERNAME / LEOENGLISH_PASSWORD，跳过真实账号登录测试")

    response = leo_client.login_mini(leo_config.username, leo_config.password)
    assert response.status_code == 200, response.text

    me_case = {
        "id": "mini_login_state",
        "name": "mini_api",
        "module": "mini_api",
        "title": "小程序登录后保持会话",
        "method": "get",
        "path": "/api/mini/me",
        "expect": {
            "status_code": 200,
            "json_equals": {
                "is_logged_in": True,
            },
        },
    }
    me = leo_client.request_case(me_case)
    assert_response(me_case, me)

