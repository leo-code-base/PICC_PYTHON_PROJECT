# -*- coding: utf-8 -*-
"""
@File    : loader_excel.py
@Author  : XuMeng
@Created : 2026/3/5 13:30
@Desc    : 负责把excel展开成case

"""
# app/core/case/loader_excel.py
from __future__ import annotations
from typing import Any, Dict, List, Tuple

from automation.app.data_engine.excel_pre_data import ExcelPreData
from automation.app.case.uid import normalize_uid

def expand_cases(begin: int, end: int) -> List[Dict[str, Any]]:
    epd = ExcelPreData(begin, end)
    cases = list(epd.replace_encry_limit())

    def _key(d: Dict[str, Any]) -> Tuple[int, int]:
        bid = int(float(d.get("id", 0) or 0))
        idx = int(d.get("idx", d.get("idx", 0) or 0))
        return (bid, idx)

    cases.sort(key=_key)

    seen = set()
    for c in cases:
        uid = normalize_uid(c)
        if uid in seen:
            raise ValueError(f"发现重复 uid（id+idx 不唯一）：{uid}")
        seen.add(uid)
        c["_uid"] = uid

    return cases


if __name__ == '__main__':
    cc= expand_cases(0,1)
    print(cc)