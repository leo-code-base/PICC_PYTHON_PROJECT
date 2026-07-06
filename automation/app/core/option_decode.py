import copy
def option_decode(res_data,dic,res_data_json_data,res_data_decry = None):
    """
    用于data 断言时，实际结果，是否需要解密后，进行断言。
    """
    # 2、判断是否加密
    try:
        if isinstance(dic['value'],str):
            clientCallInfo = eval(dic['value'])
        else:
            clientCallInfo = dic['value']
    except Exception as e:
        print(f"eval错误：{e}")
    callclientSysCode = clientCallInfo['clientCallInfo']
    res_data_copy = copy.deepcopy(res_data)
    res_json_data = res_data
    if callclientSysCode['callclientSysCode'] == "customer_segmentation" and res_data['status'] != -1 and res_data["data"] not in (None,"",[],{}):
        res_data_decode = res_data_decry
        return res_data_decode
    if callclientSysCode['callclientSysCode'] == "ACRMSELFTEST":
        res_data_decode = res_data_json_data
        return res_data_decode
    print(f"原数据返回，无解密")
    return res_data_json_data