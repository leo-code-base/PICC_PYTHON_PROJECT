from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DATA_DIR = Path(__file__).resolve().parents[2] / "test" / "data"


def load_cases(file_name: str, case_name: str = "") -> list[dict[str, Any]]:
    path = DATA_DIR / file_name
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    cases = data.get("testcases", data) if isinstance(data, dict) else data
    if not isinstance(cases, list):
        raise ValueError(f"用例文件必须是list或包含testcases字段: {path}")
    if case_name:
        return [item for item in cases if str(item.get("name", "")).lower() == case_name.lower()]
    return cases


def case_id(case: dict[str, Any]) -> str:
    return str(case.get("id") or case.get("title") or case.get("path") or "case")

