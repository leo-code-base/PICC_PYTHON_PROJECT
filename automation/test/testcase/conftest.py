# # -*- coding: utf-8 -*-
# """
# @File    : conftest.py
# @Author  : XuMeng
# @Created : 2026/4/customer_segmentation 16:05
# @Desc    :
#
# """
# # -*- coding: utf-8 -*-
# """
# @File    : conftest_缓存专用.py
# @Author  : XuMeng
# @Created : 2026/3/5 15:44
# @Desc    :
#
# """
from __future__ import annotations
from pathlib import Path
import pytest
from automation.app.core.log import logger
from automation.app.case.loader_excel import expand_cases
from automation.app.case.cache_file import (
    cache_file_for_range, atomic_write_json, wait_for_file, read_cases
)
from automation.app.case.registry import collect_ranges_from_dir

def pytest_addoption(parser):
    parser.addoption("--case-cache-key", action="store", default="default")
    parser.addoption("--case-cache-wait", action="store", default="120")

def _is_worker(config: pytest.Config) -> bool:
    return bool(getattr(config, "workerinput", None))

def pytest_sessionstart(session: pytest.Session):
    #1、拿到pytest 全局配置
    config = session.config
    #2、如果并行执行的子worker进程，直接return退出
    if _is_worker(config):
        return
    #3、如果是主进程，才会执行下面的代码
    testcase_dir = Path(__file__).resolve().parent
    ranges = collect_ranges_from_dir(testcase_dir)
    if not ranges:
        return

    logger.info(f"[cache] master prebuilding {len(ranges)} ranges: {sorted(ranges)}")

    for begin, end in sorted(ranges):
        f = cache_file_for_range(config, begin, end)
        if f.exists():
            continue
        cases = expand_cases(begin, end)
        atomic_write_json(f, {"meta": {"range": [begin, end], "count": len(cases)}, "cases": cases})
        logger.info(f"[cache] wrote {f} count={len(cases)}")

def pytest_generate_tests(metafunc: pytest.Metafunc):
    if "case" not in metafunc.fixturenames:
        return

    mod = metafunc.definition.module
    r = getattr(mod, "CASE_ID_RANGE", None)
    if not r:
        return

    begin, end = map(int, r)
    f = cache_file_for_range(metafunc.config, begin, end)

    if _is_worker(metafunc.config):
        wait_sec = int(metafunc.config.getoption("--case-cache-wait") or 120)
        wait_for_file(f, wait_sec)

    cases = read_cases(f)
    ids = [c.get("_uid", "no_uid") for c in cases]
    metafunc.parametrize("case", cases, ids=ids)
