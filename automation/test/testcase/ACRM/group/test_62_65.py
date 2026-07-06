# -*- coding: utf-8 -*-
"""
@File    : test_62_65.py
@Author  : XuMeng
@Created : 2026/3/6 15:05
@Desc    :团体客户基本信息查询-通过客户号查询接口-62
通过客户号、保单号、vin码、三证获取客户画像客户基本信息查询-106

"""
import json

from automation.app.core.common_imports import *
import json
#===================================接口测试用例=========================

CASE_ID_RANGE = (3,7)
#团体客户基本信息查询-通过客户号查询接口-62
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

        dic, dic_sql_value = encry_option(dic)
        print(f"这是测试用例-核对{dic}")
        print(f"这是测试用例-核对{dic_sql_value}")
        import json
        print(f"这是请求的value::{json.dumps(dic_sql_value,ensure_ascii=False, indent=2)}")

        logger.info(
            f"判断是否加密成功\nID:\n{dic.get('id', {})} \n请求URL\n{dic.get('interfaceUrl', {})} \n请求入参\n{dic.get('value', {})}"
        )
        #2、请求
        print(f"这是dic{dic}")
        ch = ConfigHttp(dic)
        pre_res = ch.run()
        res_data = pre_res.json()
        print(f"这是结果{res_data}")
        print(f"这是结果{res_data['data']}")

        # #3、解密
        # from common.decry_option import decry_option
        # res_data_decry = decry_option(res_data,dic)
        # print(f"这是返回的res_data{res_data}")
        #7、先断言外层
        #外层断言 传参pre_res，非json
        pa = PublicAssert(dic,pre_res,db)
        pa.public_assert()
        print(f"外层断言成功")

        # #断言data是否为空
        from automation.app.validators.data_assertions_for_res import data_assertions_for_res
        data_assertions_for_res(dic,pre_res)

# # #==================================================内层断言=========================================================
#         if res_data['data'] != None and dic['expect_data'] != "":
#             # res_data_json_data = res_data['data']
#             # from common.pre_sql_variable_substitution import pre_sql_variable_substitution
#             exp_sql_substituted = pre_sql_variable_substitution(dic, dic_sql_value)  # 替换返回参数校验的sql
#             exp_sql_1 = exp_sql_substituted
#             exp_d = db.query(exp_sql_1) #返回参数sql查询
#             res_data_json_data = option_decode(res_data, dic, res_data) #实际结果是否需要解密
#             #返回参数值 format
#             # from common.format_time_deciml_date import convert_values
#             import json
#             converted = convert_values(exp_d)
#             print(json.dumps(converted, ensure_ascii=False, indent=2))
#             json.dumps(converted, ensure_ascii=False, indent=2)
#             print(f"000{converted}")
#
#             res = res_data_json_data
#             exp_d = converted
#             print(f'res是什么类型{type(res)}')
#             print(f'res值是：{res["data"]}')
#             print(f'res值是111：{type(res["data"])}')
#             print(f'exp_d是什么类型{type(exp_d)}')
#             print(f'exp_d值{exp_d}')
#             res_data = res["data"]
#             print(f"这是长度{len(res_data['unifiedsocialcreditcode'])}")
#             # #校验业务逻辑
#             # if len(res_data["unifiedsocialcreditcode"]) != 18:
#             #     raise ValueError("身份证号必须是18")
#             # # exp_d["identify_number"] = exp_d["identify_number"][:10] + "*"*6 + exp_d["identify_number"][16:]
#             # exp_d["unifiedsocialcreditcode"] = crypt_identify_number(exp_d["unifiedsocialcreditcode"])
#             # exp_d["cust_address"] = crypt_address(exp_d["cust_address"])
#             # pa = PublicAssertData(exp_d, res,db,dic)
#             # pa.public_assert()
#             # print(f"内层第一层断言成功")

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
    pytest.main(["-vs", "test_62_65.py"])