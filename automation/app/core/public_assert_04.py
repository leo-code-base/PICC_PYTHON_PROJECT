"""
定义一一个类
customer_segmentation.定义初始化方法：
    customer_segmentation.1获取预期结果
    customer_segmentation.2获取返回的实际结果
    customer_segmentation.3先断言接口的状态码
2.定义一个对外的断言方法
    customer_segmentation.customer_segmentation 断言状态码是否正确
    customer_segmentation.2 循环断言字典里面的键值对
"""
from jsonpath import jsonpath
from automation.app.core import acrm_crypto_util
from decimal import Decimal, ROUND_HALF_UP
import copy
from automation.app.core.log import logger
import json
def normalize_amount(s):
    """把字符串金额统一格式化为两位小数"""
    return str(
        Decimal(s).quantize(Decimal("0.00"), rounding=ROUND_HALF_UP)
    )
class PublicAssert:
# customer_segmentation.定义初始化方法：
    def __init__(self,dic,pre_res,db = None):
        """
        dic 是 一个接口测试用例
        pre_res 实际结果
        db 数据库对象
        :param dic:
        :param pre_res:
        :param db:
        """
        if "expect" in dic:
            #为log 提供入参和url的信息
            dic_log = copy.deepcopy(dic)
            print(f'这是dic_LOG{dic_log}')
            dic = dic["expect"]

        if isinstance(dic, str):
            try:
                print(f"这是什么类型{type(dic)}")
                print(f"这是什么类型{dic}")
                dic = eval(dic)
                # dic = json.loads(dic)
                print(f"这是什么类型1{type(dic)}")
            except Exception as e:
                raise ValueError(f"断言数据解析失败，请检查 expect 格式是否正确：{e}")
        self.msg = ""
        self.dic_expect = dic
        print(f"这是入参456{self.dic_expect}")

        # self.db_expect = dic.get("db_assert", {})
        self.dic_expect_data = dic.get("data",{})  # 预期结果
        self.dic_expect_status = dic.get("status",{})  #预期结果状态
        # self.dic_expect_statusText = dic.get("statusText")  #预期结果statusText
        # self.dic_expect_message = dic.get("message")  #预期结果message

        self.status = pre_res.status_code
        self.pre_res = pre_res  #真实结果
        self.pre_res_json = pre_res.json()#
        # self.pre_res_json_status = pre_res.json()["status"]
        self.pre_res_json_status = pre_res.json().get("status",{})
        # self.pre_res_json_data = pre_res.json()["data"]
        self.pre_res_json_data = pre_res.json().get("data",{})
        #url
        # print(f"这是dic_log的数据类型{type(dic_log)}")

        self.dic_url = dic_log.get("interfaceUrl",{})


        #入参
        self.dic_value = dic_log.get("value",{})
        #ID
        self.dic_ID = dic_log.get("id",{})
        # print(f"这是id{self.dic_ID}")
        self.dic_IDX = dic_log.get("idx",{})
        print(f"dic_IDX{self.dic_IDX}")

        self.dic_UID = dic_log.get("_uid",{})
        print(f"dic_UID{self.dic_UID}")

        self.pro_res = acrm_crypto_util.decode(self.pre_res_json,"dev")
        self.db = db

# 2.断言
    def public_assert(self):
        assert self.status in [200, 304, 201], f"接口请求失败，状态码：{self.status} + \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} + \n请求URL\n{self.dic_url} + \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}"
        msg = ""

        if "data" in self.dic_expect:
            print(f"这是data的数据{self.dic_expect['data']}")

            del self.dic_expect["data"]
            print(f"这是删除后{self.dic_expect}")
        if "timestamp" in self.dic_expect:
            del self.dic_expect["timestamp"]
        if "data" in self.pre_res:
            del self.pre_res_json["data"]
        if "timestamp" in self.dic_expect:
            del self.pre_res_json["timestamp"]


        for k in self.dic_expect.keys():
            #这是单层的
            real = jsonpath(self.pre_res_json, f"$..{k}")
            if not real:
                msg += f"\n接口返回中未找到字段：{k} \nurl{self.dic_url} \njson入参{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}"
            elif str(self.dic_expect[k]) != str(real[0]):
                msg += f"\n字段【{k}】断言失败：预期 {self.dic_expect[k]}，实际 {real[0]} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}"

        if msg:
            print("断言失败，详情如下：")
            logger.info(f"接口请求异常警告：{msg}")
            print(json.dumps(msg, ensure_ascii=False, indent=2))
            raise AssertionError(json.dumps(msg, ensure_ascii=False, indent=2))  #  保证 main.py 调用时也能中断
        print("断言正确！")

class PublicAssertData:
    def __init__(self,data_exp,data_res,db,dic):
        print(f"这是预期结果data_exp1{data_exp}")
        self.data_res = data_res
        self.data_exp = data_exp
        print(f"这是预期结果data_exp{self.data_exp}")
        self.db = db
        self.dic_log = copy.deepcopy(dic)
        #url
        self.dic_url = self.dic_log.get("interfaceUrl",{})
        #入参
        self.dic_value = self.dic_log.get("value",{})
        #ID
        self.dic_ID = self.dic_log.get("id",{})
        self.dic_UID = self.dic_log.get("_uid",{})

    def public_assert(self):
        # if self.data_exp == {} and self.data_res != None :
        #     raise AssertionError(f"预期结果为空，实际结果不为空{self.data_res} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}")
        # if self.data_exp != {} and self.data_res == None :
        #     raise AssertionError(f"预期结果不为空，实际结果为空{self.data_res} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}")
        print(f"self.data_exp：{self.data_exp}")
        print(f"self.data_exp：{len(self.data_exp)}")

        # if self.data_res == [] or self.data_res == {} or self.data_res == "" and len(self.data_exp) != 0:
        #     raise AssertionError(f"真实数据为空{self.data_res} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}")
        if len(self.data_res) == 0 and len(self.data_exp) != 0:
            print(f"预期结果不为0，实际结果为0")
            print(f"预期结果：{self.data_exp}")
            print(f"实际结果：{self.data_res}")
            raise AssertionError(
                f"预期结果不为空，实际结果为空{self.data_res} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}")
        elif len(self.data_res) != 0 and len(self.data_exp) == 0:
            print(f"预期结果为0,实际结果不为0")
            print(f"预期结果：{self.data_exp}")
            print(f"实际结果：{self.data_res}")
            raise AssertionError(
                f"预期结果为空,实际结果不为空{self.data_res} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}")

        elif len(self.data_res) != 0 and len(self.data_exp) != 0:
            print(f"都不为空")
            print(f"预期结果：{self.data_exp}")
            print(f"实际结果：{self.data_res}")
        else:
            msg = ""
            for k in self.data_exp.keys():
                # # 这是单层的
                # if k not in self.pre_res_json:
                #     msg += f"\n接口返回中未找到字段：{k}"
                # elif self.data_exp[k] != self.data_res[k]:
                #     msg += f"\n字段【{k}】断言失败：预期 {self.dic_expect[k]}，实际 {self.pre_res_json[k]}"
                # 这是多层的
                real = jsonpath(self.data_res, f"$..{k}")
                if not real:
                    msg += f"\n接口返回中未找到字段：{k} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{self.dic_value}"
                #如果实际结果是数字，就要把数字归一化
                elif isinstance(real[0],float) or isinstance(real[0],int):
                    print("进来没")
                    if normalize_amount(self.data_exp[k]) != normalize_amount(real[0]):
                        msg += f"\n字段【{k}】断言失败：预期 {self.data_exp[k]}，实际 {real[0]} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}"
                #不是数字就直接转换为字符串进行比较
                else:

                    if str(self.data_exp[k]) != str(real[0]):
                        msg += f"\n字段【{k}】断言失败：预期 {self.data_exp[k]}，实际 {real[0]} \nID:\n{self.dic_ID} \nUID:\n{self.dic_UID} \n请求URL\n{self.dic_url} \n请求入参\n{json.dumps(self.dic_value, ensure_ascii=False, indent=2)}"
            if msg:
                print("断言失败，详情如下：")
                print(msg)
                raise AssertionError(msg)  # 保证 main.py 调用时也能中断
            print("断言正确！")


if __name__ == '__main__':
    from automation.app.data_engine.excel_pre_data import ExcelPreData
    from automation.app.adapters.gbase_client import GBbaseClient

    db = GBbaseClient()
    EXP = ExcelPreData(0,1)
    data = EXP.replace_encry_limit()
    print(f"这是A：{data[0]}")
    print(f"这是A：{len(data)}")

    # #请求
    from automation.app.core.config_http_use_session import ConfigHttp
    chttp = ConfigHttp(data[0])
    res = chttp.run()
    print(f"实际结果{res.json()}")
    #data解密数据准备
    res_data = res.json()
    print(f"这是data数据{res_data}")
    #
    # #断言+ 解密
    #
    pa = PublicAssert(data[0],res,db)
    #
    pa.public_assert()







