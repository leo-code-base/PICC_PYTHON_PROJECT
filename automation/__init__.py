# -*- coding: utf-8 -*-
"""
@File    : __init__.py.py
@Author  : XuMeng
@Created : 2026/3/19 11:52
@Desc    :

"""
import os
# # 本次报告目录：testreport/2026_02_28_15_30_00
# report_dir = os.path.join(c.reports_root_dir, time_local)
# # logger.info(f"报告将保存到：{report_dir}")


base_dir = os.path.dirname(os.path.abspath(__file__))

config_path = os.path.join(base_dir, "config")

print(f"这是地址：{config_path}")