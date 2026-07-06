# -*- coding: utf-8 -*-
"""
@File    : test_81_84.py
@Author  : XuMeng
@Created : 2026/3/6 17:03
@Desc    :  团体客户理赔情况查询-通过客户号-89
            团体客户理赔情况查询-通过vin码-90
            团体客户理赔情况查询-通过保单号-91
            团体客户理赔情况查询-通过三证-92

"""
from automation.app.core.common_imports import *

CASE_ID_RANGE = (8,12)

class TestSearch:
    @pytest.mark.smoke
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_search(self,case, db,worker_id):
        #0、复制case
        dic = dic_log = case
        #1、判断是否加密,存储变量dic_sql_value，替换给expect_data
        dic,dic_sql_value = encry_option(dic)
        logger.info(
            f"判断是否加密成功\nID:\n{dic.get('id', {})} \n请求URL\n{dic.get('interfaceUrl', {})} \n请求入参\n{dic.get('value', {})}"
        )
        #2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是结果{res_data}")

        #3、先断言外层
        #外层断言 传参pre_res，非json
        pa = PublicAssert(dic,pre_res,db)
        pa.public_assert()
        print(f"外层断言成功")

        # #断言data是否为空
        from automation.app.validators.data_assertions_for_res import data_assertions_for_res
        data_assertions_for_res(dic, pre_res)


        # # # #================================data解密后的断言================================
        # if res_data['data'] != None and dic['expect_data'] != "" or res_data['data'] == {}:
        #     res_data_json_data = res_data['data']
        #     from automation.app.utils.pre_sql_variable_substitution import pre_sql_variable_substitution
        #     exp_sql_substituted = pre_sql_variable_substitution(dic, dic_sql_value)  # 替换返回参数校验的sql
        #     exp_sql_1 = exp_sql_substituted
        #     print(f"这是替换的sql{exp_sql_1}")
        #
        #
        #     #todo : 需要根据业务补充 STATTYPE、CLASSNAME 字段
        #     # exp_d = db.query(exp_sql_1)
        #     # print(f"这是预期结果：{exp_d}")







if __name__ == '__main__':
    pytest.main(["-vs", "test_81_84.py"])