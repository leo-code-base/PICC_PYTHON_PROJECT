# -*- coding: utf-8 -*-
"""
@File    : 02_creat.py
@Author  : XuMeng
@Created : 2026/4/9 15:26
@Desc    :

"""
import json
import time

import pytest
from automation.app.core.common_imports import *
from automation.app.data_engine.excel_pre_data import ExcelPreData
from automation.app.data_engine.pre_solve2 import PreSolve

#0、登录

case_login = ExcelPreData(0,1).replace_encry_limit()


#1、查询
case_query_sceneconfig_01 = ExcelPreData(1,7).replace_encry_limit()
case_query_sceneconfig_02 = ExcelPreData(26,27).replace_encry_limit()
case_query_sceneconfig = case_query_sceneconfig_01 + case_query_sceneconfig_02

#2、创建sceneID
case_create_sceneID = ExcelPreData(7,8).replace_encry_limit()
#3、查询sceneID
case_query_sceneID = ExcelPreData(8,9).replace_encry_limit()
#4、导入客群 - 查询
case_get_file = ExcelPreData(9,10).replace_encry_limit()
#5、导入客群 - 上传csv文件
case_upload_file = ExcelPreData(10,11).replace_encry_limit()
#6、导入客群 - 下载csv文件
case_download_file = ExcelPreData(11,12).replace_encry_limit()
#7、导入客群 - 删除csv文件
case_remove_file = ExcelPreData(12,13).replace_encry_limit()

#8、场景配置-新建-暂存
case_updata_save_file = ExcelPreData(13,14).replace_encry_limit()

#9、场景配置-新建-保存
case_updata_save_file_01 = ExcelPreData(14,15).replace_encry_limit()

#10、场景配置-新建-另存为
case_updata_save_file_02 = ExcelPreData(15,16).replace_encry_limit()


#11、场景配置-编辑-提交审核
case_updata_save_file_03 = ExcelPreData(16,17).replace_encry_limit()

#12、任务配置-新建-保存
case_jobcof_updata_save_file = ExcelPreData(17,18).replace_encry_limit()


#13、任务配置-编辑-另存为
case_jobcof_updata_save_file_01= ExcelPreData(18,19).replace_encry_limit()

#14、任务配置-新建-提交审核
case_jobcof_updata_save_file_02= ExcelPreData(19,20).replace_encry_limit()

#15、任务配置-删除-另存为
case_jobcof_remove= ExcelPreData(20,21).replace_encry_limit()

#16、审核待办-通过
case_approve_pass= ExcelPreData(21,22).replace_encry_limit()

#17、审核待办-已审批任务-撤回

case_approve_recall= ExcelPreData(22,23).replace_encry_limit()

#18、审批待办-待审批-拒绝
case_approve_fail = ExcelPreData(23,24).replace_encry_limit()

#19、审核待办-已审批任务-撤回

case_approve_recall_01= ExcelPreData(24,25).replace_encry_limit()

#20、审核待办-通过
case_approve_pass_01= ExcelPreData(25,26).replace_encry_limit()





class TestCase01:
# ========================0、登录==============================================
    # @pytest.mark.smoke
    @pytest.mark.parametrize("case", case_login)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_search(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")

        # 2、请求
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
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()


    # =========================================1、查询_场景配置任务===========================================
    #todo
    # 1、查询

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case",case_query_sceneconfig)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_query_sceneconfig(self,case, db,worker_id,case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        #赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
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
            print(f"这是新的dic{dic}")

        #2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic,pre_res)
        PA.public_assert()

#=========================================2、创建sceneID===========================================
    #todo
    # 2、创建sceneID

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case",case_create_sceneID)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_create_sceneID(self,case, db,worker_id,case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        #赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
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
            print(f"这是新的dic{dic}")
        #2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        sceneID = res_data["data"]
        from automation.app.core.runtime_context import RuntimeContext
        RuntimeContext.set("sceneID",sceneID)
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic,pre_res)
        PA.public_assert()

# =========================================3、创建后查询sceneID===========================================
    #todo
    # 3、创建后查询sceneID-需要创建场景后进行查询，这个目前有钱前置

    # @pytest.mark.smoke
    # @pytest.mark.order(2)


    @pytest.mark.parametrize("case",case_query_sceneID)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_query_sceneID(self,case, db,worker_id,case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        #赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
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
            print(f"这是新的dic{dic}")
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        case_value = dic.get("value")

        case_value = eval(case_value)

        case_value["sceneId"] = s

        dic["value"] = case_value

        #2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic,pre_res)
        PA.public_assert()

# # =========================================4、查询导入客群上传的文件===========================================
    #todo
    # 4、查询导入客群上传的文件

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_get_file)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_get_file(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        case_value = case.get("value")

        case_value = eval(case_value)

        case_value["sceneId"] = s

        case["value"] = case_value

        print(f"这是用例：{case}")


        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()

    # =========================================5、导入客群上传文件===========================================
    # todo
    #  5、导入客群-上传文件

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_upload_file)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_upload_file(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        #替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        case_value = case.get("value")

        case_value = eval(case_value)

        case_value["sceneId"] = s

        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()

# =========================================6、导入客群下载文件===========================================
    # todo
    #  6、导入客群-下载文件

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_download_file)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_download_file(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        case_value = case.get("value")

        case_value = eval(case_value)

        case_value["sceneId"] = s

        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(save_download_file(pre_res))

        # res_data = pre_res.json()
        # print(f"这是结果1{res_data}")
        # PA = PublicAssert(dic, pre_res)
        # PA.public_assert()


# =========================================7、导入客群-删除文件===========================================

    # todo
    #  7、导入客群-删除文件

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_remove_file)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_remove_file(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        case_value = case.get("value")

        case_value = eval(case_value)

        case_value["sceneId"] = s

        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()







# =========================================8、场景配置-新建-暂存===========================================

    # todo
    #  8、场景配置-新建-暂存

    # @pytest.mark.smoke
    # @pytest.mark.order(2)

    # =========================================8、场景配置-新建-暂存===========================================
    @pytest.mark.parametrize("case", case_updata_save_file)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_updata_save_file(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        case_value["sceneId"] = s
        print(f"这是3：{case_value['sceneId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()





# =========================================9、场景配置-新建-保存===========================================

    # todo
    #  9、场景配置-新建-保存

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_updata_save_file_01)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_updata_save_file_01(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        case_value["sceneId"] = s
        print(f"这是3：{case_value['sceneId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()


# =========================================10、场景配置-新建-另存为===========================================

    # todo
    #  10、场景配置-新建-另存为

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_updata_save_file_02)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_updata_save_file_02(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        case_value["oldSceneId"] = s
        print(f"这是3：{case_value['sceneId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()



# =========================================11、场景配置-编辑-提交审核===========================================

    # todo
    #  11、场景配置-编辑-提交审核

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_updata_save_file_03)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_updata_save_file_03(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        case_value["sceneId"] = s
        print(f"这是3：{case_value['sceneId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()

        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        res_data = pre_res.json()
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()
#case_jobcof_updata_save_file


# =========================================12、任务配置-新建-保存===========================================

    # todo
    #  12、任务配置-新建-保存

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_jobcof_updata_save_file)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_jobcof_updata_save_file(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        case_value["sceneId"] = s
        print(f"这是3：{case_value['sceneId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        jobID = res_data["data"]
        from automation.app.core.runtime_context import RuntimeContext
        RuntimeContext.set("jobID",jobID)

        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")

        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()




# =========================================13、任务配置-编辑-另存为===========================================

    # todo
    #  13、任务配置-编辑-另存为

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_jobcof_updata_save_file_01)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_jobcof_updata_save_file_01(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        case_value["sceneId"] = s
        print(f"这是3：{case_value['sceneId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")
        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        jobID = res_data["data"]
        from automation.app.core.runtime_context import RuntimeContext
        RuntimeContext.set("jobID_01",jobID)

        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()



# =========================================14、任务配置-新建-提交审核===========================================

    # todo
    #  14、任务配置-新建-提交审核

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_jobcof_updata_save_file_02)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_jobcof_updata_save_file_02(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        job_id = RuntimeContext.get("jobID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        print(f"这是s:{job_id}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        case_value["sceneId"] = s
        case_value["jobId"] = job_id
        print(f"这是3：{case_value['sceneId']}")
        print(f"这是3：{case_value['jobId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")

        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()


# =========================================15、任务配置-删除===========================================

    # todo
    #  15、任务配置-删除

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_jobcof_remove)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_jobcof_remove(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        job_id = RuntimeContext.get("jobID_01")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        print(f"这是s:{job_id}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        case_value["sceneId"] = s
        case_value["jobId"] = job_id
        print(f"这是3：{case_value['sceneId']}")
        print(f"这是3：{case_value['jobId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")

        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()



# =========================================16、审核待办-通过===========================================

    # todo
    #  16、审核待办-通过

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_approve_pass)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_approve_pass(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        job_id = RuntimeContext.get("jobID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        print(f"这是s:{job_id}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        # case_value["sceneId"] = s
        case_value["jobId"] = job_id
        # print(f"这是3：{case_value['sceneId']}")
        print(f"这是3：{case_value['jobId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")

        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()

#case_approve_recall

# =========================================17、审核待办-已审批任务-撤回===========================================

    # todo
    #  17、审核待办-已审批任务-撤回

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_approve_recall)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_approve_recall(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        job_id = RuntimeContext.get("jobID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        print(f"这是s:{job_id}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        # case_value["sceneId"] = s
        case_value["jobId"] = job_id
        # print(f"这是3：{case_value['sceneId']}")
        print(f"这是3：{case_value['jobId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")

        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()


# =========================================18、审批待办-待审批-拒绝===========================================

    # todo
    #  18、审批待办-待审批-拒绝

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_approve_fail)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_approve_fail(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        job_id = RuntimeContext.get("jobID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        print(f"这是s:{job_id}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        # case_value["sceneId"] = s
        case_value["jobId"] = job_id
        # print(f"这是3：{case_value['sceneId']}")
        print(f"这是3：{case_value['jobId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")

        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()






#case_approve_recall_01
# =========================================19、审核待办-已审批任务-撤回===========================================

    # todo
    #  19、审核待办-已审批任务-撤回

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_approve_recall_01)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_approve_recall_01(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        job_id = RuntimeContext.get("jobID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        print(f"这是s:{job_id}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        # case_value["sceneId"] = s
        case_value["jobId"] = job_id
        # print(f"这是3：{case_value['sceneId']}")
        print(f"这是3：{case_value['jobId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")

        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()



# =========================================20、审核待办-通过===========================================

    # todo
    #  20、审核待办-通过

    # @pytest.mark.smoke
    # @pytest.mark.order(2)
    @pytest.mark.parametrize("case", case_approve_pass_01)
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_approve_pass_01(self, case, db, worker_id, case_all):
        """
        :param dic:
        :param db:
        :return:
        """
        # 赋值随便用
        dic = dic_log = case
        print(f"这是测试用例{dic}")
        print(f"这是什么类型{type(case)}")
        print(f"这是case的token{case['header']}")
        # 判断是否有依赖，有就替换没有就不替换
        if dic.get("rely") == "y":
            print(f"是否依赖{dic.get('rely')}")
            ps = PreSolve(case_all)
            header, value = ps.pre_solve(case)
            print(f"这是替换的header{header}")
            print(f"这是替换的value{value}")
            case["header"] = header
            case["value"] = value
            print(f"这是新的case{case}")
            print(f"这是新的dic{dic}")
        # 替换sceneID
        from automation.app.core.runtime_context import RuntimeContext
        s = RuntimeContext.get("sceneID")
        job_id = RuntimeContext.get("jobID")
        print(f"这是s:{s}")
        print(f"这是类型{type(case)}")
        print(f"这是s:{job_id}")
        print(f"这是类型{type(case)}")
        case_value = case.get("value")
        print(f"这是1：{case_value}")
        print(f"这是1类型：{type(case_value)}")
        if isinstance(case_value,str):
            # print("")
            case_value = json.loads(case_value)
        print(f"这是2：{case_value}")
        # case_value["sceneId"] = s
        case_value["jobId"] = job_id
        # print(f"这是3：{case_value['sceneId']}")
        print(f"这是3：{case_value['jobId']}")
        case["value"] = case_value
        print(f"这是用例：{case}")

        # 2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是状态：{pre_res.status_code}")
        print(f"这是类型:{type(pre_res)}")
        print(f"这是结果1{res_data}")
        PA = PublicAssert(dic, pre_res)
        PA.public_assert()




if __name__ == '__main__':
    from automation.app.core.runtime_context import RuntimeContext
    RuntimeContext.clear()
    print("开始")
    pytest.main(["-vs", '--dist=load', "-q", "02_creat.py"])
    # pytest.main(["-vs", '--dist=load', "-q", "02_creat.py::TestCase01::test_case_query_sceneID"])