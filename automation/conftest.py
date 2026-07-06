# -*- coding: utf-8 -*-
"""
@File    : conftest.py
@Author  : XuMeng
@Created : 2026/3/5 15:39
@Desc    : 全局db/worker_id

customer_segmentation、function
2、class
3、module
4、session


"""

from __future__ import annotations
import pytest
@pytest.fixture(scope="function")
def db():
    from automation.app.adapters.gbase_client import GBbaseClient

    conn = GBbaseClient()
    yield conn
    conn.close()

@pytest.fixture(scope="session")
def worker_id(request) -> str:
    return getattr(request.config, "workerinput", {}).get("workerid", "master")

# @pytest.fixture(scope="session")
# def case_all():
#     RD = ReadData()
#     RD_DATA = RD.read_excel()
#     return RD_DATA
