# -*- coding: utf-8 -*-
"""
@File    : case_order.py
@Author  : XuMeng
@Created : 2026/4/7 16:37
@Desc    : 客户信息

"""
import os


def get_case_list(base_dir: str) -> list[str]:

    #创建场景_新建
    a = [
        # os.path.join(base_dir, "test/testcase/CP/login.py"),
        os.path.join(base_dir,"test/testcase/CP/scene_config/create_customer_base/dependency/test_01_gateway_drop_down_enterprise_wechat_tag.py"),
        os.path.join(base_dir,"test/testcase/CP/scene_config/create_customer_base/dependency/test_02_gateway_drop_down_find.py"),
        os.path.join(base_dir,"test/testcase/CP/scene_config/create_customer_base/dependency/test_03_gateway_drop_down_group_product.py"),
        os.path.join(base_dir,"test/testcase/CP/scene_config/create_customer_base/dependency/test_00_gateway_scene_config_save_baseInfo.py"),
        os.path.join(base_dir,"test/testcase/CP/scene_config/create_customer_base/dependency/test_05_gatway_dropdown_online_attention_product.py"),
        os.path.join(base_dir,"test/testcase/CP/scene_config/create_customer_base/dependency/test_06_gatway_scene_config_get_detail_info.py"),
        os.path.join(base_dir,"test/testcase/CP/scene_config/create_customer_base/dependency/test_07_gatway_scene_config_risk_class.py"),
        os.path.join(base_dir,"test/testcase/CP/scene_config/create_customer_base/dependency/test_08_gatway_scene_config_scene_product_by_flag.py"),
    ]




    return a