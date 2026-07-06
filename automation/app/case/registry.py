# -*- coding: utf-8 -*-
"""
@File    : registry.py
@Author  : XuMeng
@Created : 2026/3/5 13:31
@Desc    :扫描testcase下所有test_*py,收集CASE_ID_RANGE)

"""
# app/core/case/registry.py
from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Set, Tuple

import pytest

def _import_module_from_path(pyfile: Path):
    name = "t_" + pyfile.stem + "_" + str(abs(hash(str(pyfile))))
    spec = importlib.util.spec_from_file_location(name, str(pyfile))
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def collect_ranges_from_dir(testcase_dir: Path) -> Set[Tuple[int, int]]:
    ranges: Set[Tuple[int, int]] = set()
    for pyfile in testcase_dir.rglob("test_*.py"):
        mod = _import_module_from_path(pyfile)
        if mod is None:
            continue
        r = getattr(mod, "CASE_ID_RANGE", None)
        if r:
            begin, end = map(int, r)
            ranges.add((begin, end))
    return ranges


