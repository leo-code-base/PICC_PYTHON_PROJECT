from __future__ import annotations

import pytest

from automation.app.leoenglish.assertions import assert_response
from automation.app.leoenglish.case_loader import load_cases


CASE = next(case for case in load_cases("leoenglish_public.json") if case["id"] == "public_003")


@pytest.mark.api
def test_api_vocab_requires_login(leo_client):
    response = leo_client.request_case(CASE)
    assert_response(CASE, response)

