import copy
from automation.app.core.log import logger
from automation.app.core import acrm_crypto_util
from automation.app.data_engine.read_config import ReadConfig
def decry_option(res_data,dic):
    """
    用于请求后，返回结果是否需要解密
    """
    # 2、判断是否加密
    try:
        if isinstance(dic['value'],str):
            clientCallInfo = eval(dic['value'])
        else:
            clientCallInfo = dic['value']
    except Exception as e:
        print(f"eval错误：{e}")
    # callclientSysCode = clientCallInfo['clientCallInfo']
    res_data_copy = copy.deepcopy(res_data)
    res_json_data = res_data
    RC = ReadConfig()
    v = RC.get_config('clientCallInfo', 'callclientSysCode')
    if v == "customer_segmentation" and res_data['status'] != -1 and res_data["data"] not in (None,"",[],{}):
        print(f"1的进来了吗？")
        # #4、返回参数解密
        if v == "customer_segmentation" and res_data['status'] != -1 and res_data["data"] not in (None,"",[],{}) :
            print(f"到了吗？")
            res_data = acrm_crypto_util.decode(res_json_data, "dev")
            print(f"打一下")
            if "解密错误！当前使用的是：测试" in res_data["data"] or "解密错误！当前使用的是：生产" in res_data["data"]:
                logger.error(f"解密错误！当前使用的是：测试：{res_data}")
                print(f"解密了吗？{res_data}")
                res_data = res_data_copy
                raise AssertionError(res_data)
            return res_data
    if v == "ACRMSELFTEST":
        print(f"无需解密!")
        return res_data
    return res_data