import re
from automation.app.core.log import logger

def pre_sql_variable_substitution(dic,dic_sql_value):
    VINNO = None
    CUSTOMER_CODE = None
    POLICYNO = None
    CUSTOMER_CODE = None
    CUSTOMER_NAME = None
    UNIFIEDSOCIALCREDITCODE = None
    UNIONID = None
    CRT_PAY_PRT = None
    CRT_PAY_PRT = None
    AGENTCODR = None
    COMCODE = None
    customerName = None
    identifyNumber = None
    provinceCode = None
    comCode = None
    statType = None

    # customer_segmentation.2获取CUSTOMER_CODE
    REQUESRT_BODY = dic_sql_value  # 现在是一个list 了
    try:
        if isinstance(REQUESRT_BODY,str):
            REQUESRT_BODY_DIC = eval(REQUESRT_BODY)
        else:
            REQUESRT_BODY_DIC = REQUESRT_BODY
    except Exception as e:
        print(f"REQUESRT_BODY 使用eval 转换类型失败{e},\n这是值：{REQUESRT_BODY}")
        logger(f"REQUESRT_BODY 使用eval 转换类型失败{e}，\n这是值：{REQUESRT_BODY}")

    for i in REQUESRT_BODY_DIC.keys():

        if i == "vinNo":
            VINNO = REQUESRT_BODY_DIC["vinNo"]
            print(f"这是VINNO：{VINNO}")
        if i == "custId":
            CUSTOMER_CODE = REQUESRT_BODY_DIC["custId"]
        if i == "policyNo":
            POLICYNO = REQUESRT_BODY_DIC["policyNo"]
        if i == "customerName":
            print("没进来码11111？")
            CUSTOMER_NAME = REQUESRT_BODY_DIC["customerName"]
            UNIFIEDSOCIALCREDITCODE = REQUESRT_BODY_DIC["identifyNumber"]
            IDENTIFY_TYPE = REQUESRT_BODY_DIC["identifyType"]
            COMCODE = REQUESRT_BODY_DIC["comCode"]
        if i == "agentCode":
            UNIONID = REQUESRT_BODY_DIC["unionid"]
            CRT_PAY_PRT = REQUESRT_BODY_DIC["crtPayPrt"]
            AGENTCODR = REQUESRT_BODY_DIC["agentCode"]

        # if i == "customerName":
        #     CUSTOMER_NAME = REQUESRT_BODY_DIC["customerName"]
        #     UNIFIEDSOCIALCREDITCODE = REQUESRT_BODY_DIC["identifyNumber"]
        #     UNIFIEDSOCIALCREDITCODE = REQUESRT_BODY_DIC["comCode"]
        try:
            if isinstance(dic['expect_data'],str):  #给excel使用
                dic_expect_data = eval(dic['expect_data'])
            else:                                   #给yaml使用
                dic_expect_data = dic['expect_data']
        except Exception as e:
            print(f"expect_data在eval转换的时候报错：{e}\n这是数据信息：{dic['expect_data']}")
        # print(f'这是断言依赖的sql_exp_sql_1{dic_expect_data["exp_sql_1"]}')

    # if isinstance(dic_expect_data["exp_sql_1"],dict):
    #     dic_expect_data["exp_sql_1"] = dic_expect_data["exp_sql_1"]
    print(f"这是我的sql{dic_expect_data['exp_sql_1']}")
    for value_i in REQUESRT_BODY_DIC.keys():
        if value_i == "custId":
            exp_sql_substituted = re.sub(r"\$\{CUSTOMER_CODE\}", CUSTOMER_CODE, dic_expect_data["exp_sql_1"])
            print(f"这是替换后的sql{exp_sql_substituted}")
        if value_i == "policyNo":
            exp_sql_substituted = re.sub(r"\$\{POLICYNO\}", POLICYNO, dic_expect_data["exp_sql_1"])
            print(f"这是替换后的sql{exp_sql_substituted}")
        if value_i == "vinNo":
            exp_sql_substituted = re.sub(r"\$\{VINNO\}", VINNO, dic_expect_data["exp_sql_1"])
            print(f"这是替换后的sql{exp_sql_substituted}")
        if value_i == "customerName":
            exp_sql_customer_code_three = re.sub(r"\$\{CUSTOMER_NAME\}", CUSTOMER_NAME, dic_expect_data["exp_sql_1"])
            exp_sql_customer_code_three = re.sub(r"\$\{COMCODE\}", COMCODE, exp_sql_customer_code_three)
            exp_sql_substituted = re.sub(r"\$\{UNIFIEDSOCIALCREDITCODE\}", UNIFIEDSOCIALCREDITCODE, exp_sql_customer_code_three)
            print(f"这是替换后的sql{exp_sql_substituted}")
        if value_i == "agentCode":
            print(f"进来啦了吗agentcode？")
            exp_sql_wx = re.sub(r"\$\{UNIONID\}", UNIONID, dic_expect_data["exp_sql_1"])
            exp_sql_customer_code = re.sub(r"\$\{CRT_PAY_PRT\}", CRT_PAY_PRT, exp_sql_wx)
            exp_sql_substituted = re.sub(r"\$\{AGENTCODR\}", AGENTCODR, exp_sql_customer_code)
            print(f"这是替换后：{exp_sql_substituted}")
        #
        # if value_i == "customerName":
        #     exp_sql_comcode = re.sub(r"\$\{COMCODE\}", COMCODE, dic_expect_data["exp_sql_1"])
        #     exp_sql_substituted = re.sub(r"\$\{UNIFIEDSOCIALCREDITCODE\}", UNIFIEDSOCIALCREDITCODE, exp_sql_comcode)
    return exp_sql_substituted