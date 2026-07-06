# -*- coding: utf-8 -*-
"""
@File    : test_60.py
@Author  : XuMeng
@Created : 2026/4/27 14:06
@Desc    :

"""
from automation.app.core.common_imports import *
'''
调试使用---
产品推荐人保微信小程序支付 服务接口-60
'''
#====================================excel=========================
CASE_ID_RANGE = (0, 2)
# #产品推荐人保微信小程序支付 服务接口
print(f"这是数据{CASE_ID_RANGE}")
logger.info(f"获取数据成功！")
class TestSearch:
    # @pytest.mark.smoke
    # @pytest.mark.run(order=1)
    @allure.title("{case[title]}")
    @allure_assertion()
    # @pytest.mark.parametrize("dic",all_list)
    def test_case_search(self,case, db,worker_id):
        """
        :param dic:
        :param db:
        :return:
        """
        dic = dic_log = case
        print(f"这是测试用例============={dic}")
        #1、判断是否加密,存储变量dic_sql_value，替换给expect_data
        dic, dic_sql_value = encry_option(dic)
        logger.info(
            f"判断是否加密成功\nID:\n{dic.get('id', {})} \nUID:{dic.get('_uid', {})} \n请求URL\n{dic.get('path', {})} \n请求入参\n{dic.get('value', {})}"
        )
        print("TEST:", "pid=", os.getpid(), "worker_id=", worker_id)
        print(f"TEST_PID={os.getpid()}")
        #2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是结果{res_data}")
        # print(f"这是结果{res_data['data']}")
        #3、解密
        # from app.core.decry_option import decry_option
        # res_data_decry = decry_option(res_data,dic)
        # print(f"这是返回的res_data111{res_data}")
        # print(f"这是返回的res_data222{res_data_decry}")
#         #4、先断言外层，无需解密
        #外层断言 传参pre_res，非json
        pa = PublicAssert(dic,pre_res,db)
        pa.public_assert()
        print(f"外层断言成功")
        logger.info(f"外层断言成功\nID:\n{dic.get('id',{})} \n请求URL\n{dic.get('interfaceUrl',{})} \n请求入参\n{dic.get('value',{})}")
        # # #断言data是否为空
        # from automation.app.validators.data_assertions_for_res import data_assertions_for_res
        # data_assertions_for_res(dic,pre_res)

        # #================================data解密后的断言================================
            #todo : 可能辉报错
        if res_data['data'] != None and dic['expect_data'] != "" or res_data['data'] == {}:
            res_data_json_data = res_data['data']
            from automation.app.utils.pre_sql_variable_substitution import pre_sql_variable_substitution
            exp_sql_substituted = pre_sql_variable_substitution(dic, dic_sql_value)  # 替换返回参数校验的sql
            exp_sql_1 = exp_sql_substituted
            print(f"这是替换的sql{exp_sql_1}")
            #todo : 可能辉报错
            exp_d = db.query(exp_sql_1)
            print(f"这是预期结果：{exp_d}")
            print(f"实际结果: {res_data['data']}")
            # 2.2data断言
            from automation.app.core.public_assert_04 import PublicAssertData
            pa = PublicAssertData(exp_d, res_data_json_data, db,dic)
            pa.public_assert()
            print(f"内层断言成功")
            logger.info(f"内层断言成功！")


if __name__ == '__main__':
    print("开始")
    pytest.main(["-vs", "test_60.py"])














    # pytest.main(["-vs","-n","1",'--dist=load',"-q","test_60_newportrait_prodrecommend_productrecommendWxxcxZhiFuSearch.py"])
    # # import subprocess, sys
    #
    # subprocess.run([sys.executable, "-m", "pytest",
    #                 "-vs", "-s", "-n", "4", "--dist=load",
    #                 r"D:\PICC_PYTHON_PROJECT\test\testcase\ACRM\test_60_newportrait_prodrecommend_productrecommendWxxcxZhiFuSearch.py"])

    # print(f"现在能打印吗")
    # subprocess.run([sys.executable, "-m", "pip", "show", "pytest-xdist"], check=False)
    # print(f"现在能打印吗111")
    # subprocess.run([sys.executable, "-m", "pytest", "--version"], check=False)