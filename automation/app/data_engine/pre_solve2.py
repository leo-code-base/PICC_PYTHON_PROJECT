from automation.app.data_engine.read_config import ReadConfig
def replace_placeholders(payload, extract_dict):
    """
    将请求参数中的 ${var} 占位符替换成 SQL 查询结果 extract_dict 中的值
    :param payload: dict/list/str，支持嵌套 JSON
    :param extract_dict: dict，SQL 查询结果，比如 {"phoneNumber": "17313328687", "userId": "1001"}
    :return: 替换后的 payload
    """
    # 定义一个正则，匹配 ${xxx} 这种格式
    pattern = re.compile(r"\$\{(.*?)\}")
    def replacer(match):
        """
        每次匹配到 ${xxx} 时会调用这个函数
        :param match: re.Match 对象
        :return: 替换后的字符串
        """
        var_name = match.group(1)  # 拿到占位符里的变量名，比如 "phoneNumber"
        # 从查询结果字典中取值，如果取不到就保持原样
        return str(extract_dict.get(var_name, match.group(0)))
    # ---- 根据 payload 类型递归替换 ----
    if isinstance(payload, str):
        # 如果是字符串，直接替换占位符
        return pattern.sub(replacer, payload)
    elif isinstance(payload, dict):
        # 如果是字典，递归替换每个 key 和 value
        return {k: replace_placeholders(v, extract_dict) for k, v in payload.items()}
    elif isinstance(payload, list):
        # 如果是列表，递归替换每个元素
        return [replace_placeholders(i, extract_dict) for i in payload]
    else:
        # 其他类型（数字、None 等），原样返回
        return payload
def fix_excel_json(text):
    # 去掉 Excel 里真实存在的换行 / 回车 / tab，替换成合法 JSON 写法
    text = text.replace('\r\n', '\\n').replace('\n', '\\n').replace('\t', '\\t')
    # 修复 SQL 内的反斜杠 `\` → `\\`
    text = text.replace('\\', '\\\\')
    return text
def clean_sql(sql: str) -> str:
    """
    清理 SQL 字符串中的换行、制表符、多余空格等无效字符。

    示例：
        原始：
            SELECT *
            FROM users
            WHERE name = 'Leo';
        清理后：
            SELECT * FROM users WHERE name = 'Leo';
    """
    if not sql:
        return ""
    # 去除换行符、制表符
    sql = sql.replace("\n", " ").replace("\r", " ").replace("\t", " ")
    # 连续空格压缩为一个空格
    sql = re.sub(r"\s+", " ", sql)
    # 去掉首尾空格
    return sql.strip()

# Note 这是原版
def replace_parm(excel_dit,db):   # 替换 value 参数  replace_parameter
    """
    customer_segmentation、先替接口入参换公共参数
    2、在替换入参依赖的sql的SIZR
    3、
    :param excel_dit:
    :param db:
    :return:
    """


    #customer_segmentation、调换value 初始化变量
    callclientSysCode = None
    callInterfaceVersion = None
    callclientSysName = None
    calledCustmerType = None
    callSceneCode = None
    callInterfaceDesc = None
    SIZE = None

    #2、获取请求参数 clientCallInfo
    RC = ReadConfig()
    callclientSysCode = RC.get_config("clientCallInfo", "callclientSysCode")
    callInterfaceVersion = RC.get_config("clientCallInfo", "callInterfaceVersion")
    callclientSysName = RC.get_config("clientCallInfo", "callclientSysName")
    calledCustmerType = RC.get_config("clientCallInfo", "calledCustmerType")
    callSceneCode = RC.get_config("clientCallInfo", "callSceneCode")
    callInterfaceDesc = RC.get_config("clientCallInfo", "callInterfaceDesc")
    #3、获取 SIZE 的值
    SIZE = RC.get_config("db","sql_limit")
    #4、用excel的时候，需要用这个做清洗sql
    if isinstance(excel_dit["extract"],str):
        excel_dit["extract"] = clean_sql(excel_dit["extract"])

    #2、用excel维护的时候，需要进行转换
    if isinstance(excel_dit["extract"],str):
        try:
            extract_sql = eval(excel_dit["extract"])
        except Exception:
            extract_sql = excel_dit["extract"]
    else:
        extract_sql = excel_dit["extract"]
    excel_value = excel_dit["value"]
    #获取clientCallInfo
    if isinstance(excel_value,str):
        excel_value = eval(excel_value)

    elif isinstance(excel_value,dict):
        excel_value = excel_value
    else:
        print(f"类型未知{excel_value}：{type(excel_value)}")
    excel_value_clientCallInfo = excel_value["clientCallInfo"]
    excel_value_clientCallInfo["callclientSysCode"] = callclientSysCode
    excel_value_clientCallInfo["callInterfaceVersion"] = callInterfaceVersion
    excel_value_clientCallInfo["callclientSysName"] = callclientSysName
    excel_value_clientCallInfo["calledCustmerType"] = calledCustmerType
    excel_value_clientCallInfo["callSceneCode"] = callSceneCode
    excel_value_clientCallInfo["callInterfaceDesc"] = callInterfaceDesc
    excel_value["clientCallInfo"] = excel_value_clientCallInfo
    print(f"这是什么类型ext_sql{extract_sql}")
    if isinstance(extract_sql,dict):
        for v in extract_sql.values():
            exp_sql_substituted = re.sub(r"\$\{SIZE\}", SIZE, v)
            print(f"这是替换后的sql{exp_sql_substituted}")
    elif isinstance(extract_sql,str):
        exp_sql_substituted = re.sub(r"\$\{SIZE\}", SIZE, extract_sql)
        print(f"这是替换后的sql{exp_sql_substituted}")
    sql_value_limit_list = []
    # n = 0
    if isinstance(extract_sql,dict):
        #这是循环查询组装入参/ 直接遍历了查询sql
        for v in extract_sql.values():
            sql_value = db.query_all(v)
            for i in sql_value:
                i = {k: (v[:10] if isinstance(v, str) and len(v) >= 19 and v[10] == ' ' else v)
                        for k, v in i.items()}
                sql_value_limit_list.append(i)
    elif isinstance(extract_sql,str):
        v = extract_sql
        sql_value = db.query_all(v)
        for i in sql_value:
            i = {k: (v[:10] if isinstance(v, str) and len(v) >= 19 and v[10] == ' ' else v)
                 for k, v in i.items()}
            sql_value_limit_list.append(i)


    dic_limit_list = [] #存放多个入参。
    for i in sql_value_limit_list:
        filled_value = replace_placeholders(excel_value, i)
        excel_dit["value"] = filled_value
        dic_limit_list.append(excel_dit["value"])
    print(f"这是替换后的list{dic_limit_list}")
    return dic_limit_list



#================================

import re
import json
from jsonpath import jsonpath
from automation.app.core.config_http_use_session import ConfigHttp
from automation.app.core.log import logger


class DummyResponse:
    """
    模拟响应对象，只保留我们依赖替换真正需要的内容：
    customer_segmentation. json 响应体
    2. headers 响应头
    """

    def __init__(self, json_data, headers=None):
        self._json = json_data
        self.headers = headers or {}

    def json(self):
        return self._json


class PreSolve:
    """
    前置依赖处理类

    作用：
    customer_segmentation. 扫描当前用例 header / value 中的 ${id:field}
    2. 自动执行依赖接口
    3. 缓存依赖接口响应
    4. 替换当前接口中的依赖占位符
    """

    # 匹配 ${33:cptjtoken} 这种格式
    DEP_PATTERN = re.compile(r"\${(\d+):(.+?)}")

    def __init__(self, all_test_data):
        """
        :param all_test_data: 所有测试用例列表
        """
        self.all_data = all_test_data

        # 缓存依赖接口的响应结果
        # 格式：
        # {
        #   "33": DummyResponse(...)
        # }
        self.res_dict = {}

        # 建立用例 id -> 用例数据 的映射，避免每次遍历
        self.case_map = {}
        for case in all_test_data:
            case_id = self.normalize_case_id(case.get("id"))
            if case_id:
                self.case_map[case_id] = case

    @staticmethod
    def normalize_case_id(case_id):
        """
        统一处理 Excel 里的 id 格式
        例如：
            33
            33.0
            "33"
        最终都转成 "33"
        """
        try:
            return str(int(float(case_id)))
        except Exception:
            return None

    def pre_solve(self, case_data):
        """
        前置依赖总入口

        处理步骤：
        customer_segmentation. 判断当前用例是否开启 rely
        2. 扫描 header / value 中的依赖占位符
        3. 执行所有依赖接口
        4. 替换当前 header / value
        """
        rely_value = str(case_data.get("rely", "")).strip().lower()
        if rely_value != "y":
            logger.info(f"当前用例《{case_data.get('title', '未命名用例')}》未开启依赖")
            return case_data.get("header", {}), case_data.get("value", {})

        # customer_segmentation. 收集依赖占位符
        placeholders = self.collect_placeholders(case_data)

        # 2. 执行依赖接口
        for dep_id, _field in placeholders:
            self.execute_dependency(dep_id)

        # 3. 替换当前 header / value
        header, value = self.process_row(case_data, self.res_dict)

        return header, value

    def collect_placeholders(self, case_data):
        """
        只扫描当前用例的 header 和 value 中的依赖表达式

        返回示例：
        [
            ("33", "cptjtoken"),
            ("2", "Set-Cookie")
        ]
        """
        raw_header = str(case_data.get("header", ""))
        raw_value = str(case_data.get("value", ""))

        matches = []
        matches.extend(self.DEP_PATTERN.findall(raw_header))
        matches.extend(self.DEP_PATTERN.findall(raw_value))

        # 去重
        return list(set(matches))

    def execute_dependency(self, dep_id):
        """
        执行依赖接口
        如果已经执行过，就直接跳过
        """
        if dep_id in self.res_dict:
            return

        dep_case = self.case_map.get(dep_id)
        if not dep_case:
            logger.error(f"未找到依赖接口，ID={dep_id}")
            return

        logger.info(f"开始执行依赖接口，ID={dep_id}，名称={dep_case.get('name')}")

        replace_dep_case = replace_token(dep_case)
        print(f"这里执行了吗？")
        # 发请求
        ch = ConfigHttp(replace_dep_case)
        response = ch.run()

        # 尝试解析响应体 json
        try:
            res_json = response.json()
        except Exception:
            res_json = {}

        # 打印调试信息（你现在排查很需要这个）
        try:
            logger.info(f"依赖接口[{dep_id}]响应头: {dict(response.headers)}")
        except Exception:
            logger.info(f"依赖接口[{dep_id}]响应头无法转dict，原始值: {response.headers}")

        logger.info(f"依赖接口[{dep_id}]响应体: {res_json}")

        # 缓存响应
        self.res_dict[dep_id] = DummyResponse(res_json, getattr(response, "headers", {}))

        # 重点是 getattr的用法，扩展：hasattr，setattr.

    @staticmethod
    def get_dependency_value(response, field):
        """
        从依赖接口响应中取值

        规则：
        customer_segmentation. 先从 headers 里取
        2. 取不到，再从 body(json) 里用 jsonpath 查

        比如：
            ${33:cptjtoken}   -> response.headers["cptjtoken"]
            ${2:Set-Cookie}   -> response.headers["Set-Cookie"]
            ${5:token}        -> response.json() 里找 token
        """

        # ===== customer_segmentation. 先查 headers（大小写兼容）=====
        headers = response.headers or {}

        # 先直接按原字段取
        if field in headers:
            value = headers.get(field)
            # 如果是 Set-Cookie，只取主 cookie，去掉 ; 后面属性
            if str(field).lower() == "set-cookie" and isinstance(value, str):
                return value.split(";")[0]
            return value

        # 再做一次大小写不敏感匹配
        for k, v in headers.items():
            if str(k).lower() == str(field).lower():
                if str(field).lower() == "set-cookie" and isinstance(v, str):
                    return v.split(";")[0]
                return v

        # ===== 2. 再查 body =====
        try:
            values = jsonpath(response.json(), f"$..{field}")
            if values:
                return values[0]
        except Exception:
            pass

        return ""

    @classmethod
    def recursive_replace(cls, data, res_dict):
        """
        递归替换依赖占位符
        支持：
        - str
        - dict
        - list
        """

        if isinstance(data, str):
            matches = cls.DEP_PATTERN.findall(data)

            if not matches:
                return data

            for case_id, field in matches:
                response = res_dict.get(case_id)
                if not response:
                    continue

                value = cls.get_dependency_value(response, field)

                # 替换当前占位符
                data = data.replace(f"${{{case_id}:{field}}}", str(value))

            return data

        elif isinstance(data, dict):
            return {k: cls.recursive_replace(v, res_dict) for k, v in data.items()}

        elif isinstance(data, list):
            return [cls.recursive_replace(i, res_dict) for i in data]

        return data

    @classmethod
    def process_row(cls, row_dict, res_dict):
        """
        处理当前用例：
        customer_segmentation. 把 header / value 尝试解析成对象
        2. 递归替换占位符
        3. 返回替换后的结果
        """
        try:
            raw_value = row_dict.get("value", "{}") or "{}"
            raw_header = row_dict.get("header", "{}") or "{}"

            # value 尝试转对象
            try:
                value = json.loads(raw_value)
            except Exception:
                value = raw_value

            # header 尝试转对象
            try:
                header = json.loads(raw_header)
            except Exception:
                header = raw_header

            replaced_value = cls.recursive_replace(value, res_dict)
            replaced_header = cls.recursive_replace(header, res_dict)

            logger.info(f"替换后的 header: {replaced_header}")
            logger.info(f"替换后的 value: {replaced_value}")

            return replaced_header, replaced_value

        except Exception as e:
            logger.error(f"当前用例处理失败：{e}")
            return {}, {}

def replace_token(excel_dit):
    import configparser
    CONFIG_PATH = r"D:\PICC_PYTHON_PROJECT_1\automation\config\token.ini"
    config = configparser.ConfigParser()
    config.read(CONFIG_PATH,encoding="utf-8")

    cptjtoken_value = config.get("ACCOUNT_TOKEN","cptjtoken")
    print(f"cptjtoken_value:{cptjtoken_value}")
    header = excel_dit.get("header")
    print(f"这是什么类型：{type(header)}")
    if isinstance(header,str):
        header = eval(header)
    print(f"这是什么类型：{type(header)}")
    if header is None:
        header = {}
    # header["cptjtoken"] = cptjtoken_value
    # excel_dit["header"] = header
    return excel_dit

# ===== 使用示例 =====
if __name__ == "__main__":
    # from automation.app.data_engine.read_data import ReadData
    # from automation.app.adapters.gbase_client import GBbaseClient
    # db = GBbaseClient()
    # res = ReadData()
    # data = res.read_excel()[34]
    # print(data)
    # print(f"替换前结果{data['value']}")
    # dic_list = replace_parm(data,db)
    #
    # for i in dic_list:
    #     print(f"这是循环入参{type(i)}")
    #     print(f"这是循环入参{json.dumps(i,indent=4,ensure_ascii=False)}")




    from automation.app.data_engine.read_data import ReadData

    # db = GBbaseClient()
    # res = ReadData()
    # data_rd = res.read_excel()
    # data = res.read_excel()[10]
    # print(f"这是数据{data}")
    # ps = PreSolve(data_rd)
    # header,value = ps.pre_solve(data)
    #
    # print("替换后的header",header)
    # print("替换后的value",value)


    res = ReadData()
    data_rd = res.read_excel()
    data = res.read_excel()[11]
    print(replace_token(data)["header"])








