# -*- coding: utf-8 -*-
"""
@File    : data_assertions_for_res.py
@Author  : XuMeng
@Created : 2026/4/20 10:09
@Desc    :

"""
import json
def data_assertions_for_res(dic,pre_res):

    print(f"这是传的dic的字段{dic}")
    res_data = pre_res.json()
    print(f"这是res_DATA{res_data}")
    if res_data["data"] == {} or res_data["data"] == [] or res_data["data"] == "" or res_data["data"] == None or res_data["data"] == "NULL" or res_data["data"] == "null":
        print(f"data为空")
        raise AssertionError(
            f"真实数据data为空{res_data['data']} \nID:\n{dic.get('id',{})} \nUID:\n{dic.get('_uid',{})} \n请求URL\n{dic.get('interfaceUrl')} \n请求入参\n{json.dumps(dic.get('value',{}), ensure_ascii=False, indent=2)}")
    print(f"data assertions for resp,data不为空")