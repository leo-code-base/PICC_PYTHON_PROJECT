# -*- coding: utf-8 -*-
"""
@File    : test_61.py
@Author  : XuMeng
@Created : 2026/3/6 13:15
@Desc    :通过保单号获取指定标签查询接口-61(雪丽脚本已覆盖)/and 通过保单号查询客户画像客户全部标签-99

"""
import json

from automation.app.core.common_imports import *
#====================================测试用例脚本=========================
CASE_ID_RANGE = (2, 3)
class TestSearch:
    # @pytest.mark.smoke
    @allure.title("{case[title]}")
    @allure_assertion()
    def test_case_search(self,case, db,worker_id):
        """
        :param dic:
        :param db:
        :return:
        """
        dic = dic_log = case
        #1、判断是否加密,存储变量dic_sql_value，替换给expect_data

        dic,dic_sql_value = encry_option(dic)
        logger.info(
            f"判断是否加密成功\nID:\n{dic.get('id', {})} \n请求URL\n{dic.get('interfaceUrl', {})} \n请求入参\n{dic.get('value', {})}"
        )

        print(f"这是dic{json.dumps(dic['value'],ensure_ascii=False, indent=2)}")
        print(f"这是什么类型header{dic['header']}")
        # print(f"这是dic_header_json{json.dumps(dic['header'],ensure_ascii=False, indent=2)}")
        #2、请求
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是结果{res_data}")
        # # print(f"这是结果{res_data['data']}")
        # #
        # # # #3、解密
        # # # from common.decry_option import decry_option
        # # # res_data_decry = decry_option(res_data,dic)
        # # # print(f"这是返回的res_data{res_data}")
        #7、先断言外层
        #外层断言 传参pre_res，非json
        pa = PublicAssert(dic,pre_res,db)
        pa.public_assert()
        print(f"外层断言成功")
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
    pytest.main(["-vs", "test_61.py"])



