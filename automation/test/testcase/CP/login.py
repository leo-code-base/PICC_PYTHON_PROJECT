# -*- coding: utf-8 -*-
"""
@File    : login.py
@Author  : XuMeng
@Created : 2026/3/17 17:21
@Desc    :

"""
import time

import pytest
from automation.app.core.common_imports import *
from automation.app.data_engine.excel_pre_data import ExcelPreData
from automation.app.data_engine.pre_solve2 import PreSolve
#====================================测试用例脚本=========================
EP = ExcelPreData(0,1)
EP_DATA = EP.replace_encry_limit()
print(f"这是{EP_DATA}")
print(f"这是EP_DATA长度{len(EP_DATA)}")
class TestSearch:
    # @pytest.mark.smoke
    @pytest.mark.parametrize("case",EP_DATA)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_search(self,case, db,worker_id,case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        #赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        #判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")

        #2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        from automation.app.core.token_store import save_token_to_ini
        save_token_to_ini(pre_res.headers['cptjtoken'])
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是header:{pre_res.headers['cptjtoken']}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        time.sleep(5)
        PA = PublicAssert(dic,pre_res)
        PA.public_assert()


if __name__ == '__main__':
    print("开始")
    pytest.main(
        ["-vs", '--dist=load', "-q", "login.py"])
