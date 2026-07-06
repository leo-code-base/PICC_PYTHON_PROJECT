from automation.app.core.acrm_crypto_util import encrypt_dic
from automation.app.data_engine.read_config import ReadConfig
import copy
def encry_option(dic):
    # print(f"<<<进来了码>>>")
    empty_list = []
    RC = ReadConfig()
    # customer_segmentation、存储变量，替换给expect_data
    dic_sql_value = copy.deepcopy(dic['value'])
    print(f"这是什么类型dic_sql_value{type(dic_sql_value)}")
    print(f"这是空字符串测试{dic_sql_value}")
    if isinstance(dic_sql_value,str):
        dic_sql_value = eval(dic_sql_value)
        print(f"这是什么类型dic_sql_value{type(dic_sql_value)}")
    for k,v in dic_sql_value.items():
        # print(f"这是值{k,v}")
        if v == "${EMPTY}":
            empty_list.append(k)
            # print(f"这是空字符串-empty")
    # 2、判断是否加密,excel和yaml读取后的数据类型不同，所以需要判断
    v = RC.get_config('clientCallInfo', 'callclientSysCode')
    # print(f"打印的repr:{repr(v)}，len:{v}")
    if v.strip() == "customer_segmentation":
        try:
            # print(f"<<<进来加密了吗>>>")
            dic = encrypt_dic(dic, "dev")
            print(f"这是加密后{dic}")
            if len(empty_list) > 0:
                for i in empty_list:
                    dic_empty = dic["value"]
                    print(f"dic_empty==:{dic_empty}")
                    dic_empty[i] = "8bo3L1ePxiI="
            return dic,dic_sql_value
        except Exception as e:
            print(f"加密失败:{e}")
        print(f"这是未加密{dic}")
        return dic,dic_sql_value
    else:
        return dic,dic_sql_value
        print(f"无需加密！！！")



