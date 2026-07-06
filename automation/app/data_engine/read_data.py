import os
import json
import xlrd
import yaml
from automation.app.data_engine.read_config import ReadConfig





#工具方法
def normalize_sql(sql: str) -> str:
    """
    把多行 SQL 压成一行，去掉所有换行/多余空白
    """
    if not isinstance(sql, str):
        return sql
    return " ".join(sql.split())
#组装参数
def build_api_base_url(protocol:str,host:str,port:str,path:str):
    if port and path:
        return f"{protocol}://{host}:{port}{path}"
    return f"{protocol}://{host}"
class ReadData():
    def __init__(self):
        self.RC = ReadConfig()

        if self.RC.get_config('PATH_FILE','file_name')[-4:] == ".xls":
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            print(f"这是base_dir{base_dir}")
            self.path_name = os.path.join(base_dir, "test/data", f"{self.RC.get_config('PATH_FILE','file_name')}")  # ← 修改为你的文件名cases_consisdent_with.xls
            print(f"📖 当前用例路径：{self.path_name}")
            self.read_book = xlrd.open_workbook(self.path_name)
            self.sheet = self.read_book.sheet_by_index(0)
            self.max_row = self.sheet.nrows

            self.max_col = self.sheet.ncols
            self.first_row = self.sheet.row_values(0)
        elif self.RC.get_config('PATH_FILE','file_name')[-5:] == ".json":
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            self.json_path = os.path.join(base_dir, "test/data", f"{self.RC.get_config('PATH_FILE','file_name')}")

        elif self.RC.get_config('PATH_FILE','file_name')[-5:] == ".yaml":
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            self.yaml_path = os.path.join(base_dir, "test/data", f"{self.RC.get_config('PATH_FILE','file_name')}")

    def read_excel(self):
        try:
            res_list = []
            for i in range(1, self.max_row):
                row_values = self.sheet.row_values(i, 0)
                # print(f"这是什么类型{type(row_values)}")
                # 去除字段中的前后空格
                cleaned = [str(cell).strip() if isinstance(cell, str) else cell for cell in row_values]
                # 跳过空行
                if all([v == '' for v in cleaned]):
                    continue
                data_dict = dict(zip(self.first_row, cleaned))
                # 模块名归一化处理
                if "name" in data_dict:
                    data_dict["name"] = data_dict["name"].strip().lower()
                # 获取protocol、host、port
                proticol = self.RC.get_config("API_HOST", "procotol")
                api_host = self.RC.get_config("API_HOST", "api_host")
                port = self.RC.get_config("API_HOST", "port")
                # print(f"111{proticol}、{api_host}、{port}、{data_dict['path']}")
                data_dict["interfaceUrl"] = build_api_base_url(proticol,api_host,port,data_dict["path"])
                res_list.append(data_dict)
            return res_list
        except Exception as e:
            print(f"请设置config.ini文件的PATH_FILE-file_name\t\n{e}")
            raise "文件格式错误"
    def read_excel_by_name(self, name_name: str):
        """按模块名筛选Excel用例，name 不区分大小写"""
        all_data = self.read_excel()
        return [d for d in all_data if d.get("name", "").lower() == name_name.lower()]

    def read_json(self):
        try:
            with open(self.json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"请设置config.ini文件的PATH_FILE-file_name\t\n{e}")
            raise "文件格式错误"

    def read_json_by_name(self, name_name: str):
        all_data = self.read_json()
        return [d for d in all_data if d.get("name", "").lower() == name_name.lower()]

    def read_yaml(self):
        try:
            with open(self.yaml_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                # return data.get("testcase",[])  # 把 testcase 列表取出来返回
                testcases = data.get("testcases",[])  # 把 testcase 列表取出来返回
            for item in testcases:
                # extract 里的 SQL
                extract = item.get("extract", {})
                print(f"extract的数据类型:{type(extract)}")
                try:
                    if isinstance(extract,str):
                        extract = eval(extract)
                    if isinstance(extract,dict):
                        extract = extract
                except Exception as e:
                    print(f"报错了，这是报错信息：{e}")

                for k, v in extract.items():
                    if isinstance(v, str):
                        extract[k] = normalize_sql(v)
                # expect_data 里的 SQL
                expect_data = item.get("expect_data", {})
                if isinstance(expect_data, dict):
                    for k, v in expect_data.items():
                        if isinstance(v, str):
                            expect_data[k] = normalize_sql(v)

                # 获取protocol、host、port
                proticol = self.RC.get_config("API_HOST", "procotol")
                api_host = self.RC.get_config("API_HOST", "api_host")
                port = self.RC.get_config("API_HOST", "port")
                print(f"111{proticol}、{api_host}、{port}、{item['path']}")
                item['interfaceUrl'] = build_api_base_url(proticol,api_host,port,item["path"])
            return testcases
        except Exception as e:
            print(f"请设置config.ini文件的PATH_FILE-file_name\t\n{e}")
            raise "文件格式错误"
    def read_yaml_by_name(self, name_name: str):
        all_data = self.read_yaml()
        return [d for d in all_data if d.get("name", "").lower() == name_name.lower()]



if __name__ == '__main__':
    rd = ReadData()
    #=================excel=======================================================================================================
    # 打印全部
    all_data = rd.read_excel()
    print(all_data)
    # data = all_data[0].get("expect",{})
    # data = all_data[0].get("value",{})
    # print(data)
    #=============yaml=======================================

    # yaml_all_data = rd.read_yaml()
    # print(yaml_all_data)
    # data = yaml_all_data[0].get("expect",{})
    # print(data)
    # #===============json===============================
    # json_all_data = rd.read_json()
    # print(json_all_data)






    # from common.diff_assert import
    #======================yaml======================================
    # read_yaml = rd.read_yaml_by_name("/newportrait/prodrecommend/productrecommendwxxcxzhifuseaself.RCh")
    # read_yaml = rd.read_yaml()
    # print(f"这是读取的yaml{read_yaml[0:2]}")
    # print(f"这是yaml的长度:{len(read_yaml)}")
    # print(f"这是yaml的长度:{read_yaml[19]}")


    # read_excel = rd.read_excel()
    # print(f"这是{read_excel[0:2]}")


#====================== 测试 断言的 数据
    # import json
    # # from diff_assert import assert_json_equal, DiffOptions
    # # from common import read_data
    # import os
    # from common.deep_asserts import assert_deep_by_list_keys
    # # rd = read_data.ReadData()
    # base_dir = os.path.dirname(os.path.dirname(__file__))
    # json_path = os.path.join(base_dir, "testdata", "reality_test.json")  # reality
    # with open(json_path, 'r', encoding='utf-8') as f:
    #     all_data = json.load(f)
    # reality = all_data["contractTDBObjList"]
    # print(reality)
#===========================测试 数据供给的===================
#     from http.client import responses
#     from common import acrm_crypto_util
#     from common.gbase_client import GBbaseClient
#     from common.pre_solve2 import replace_placeholders
#
#     test_data_acrm = rd.read_excel()
#     dic = test_data_acrm[30:31]
#     print(dic)
#
#     dic_paths = eval(dic[0]["expect_paths"])
#     print(dic)
#     print(f"这是路径{dic_paths}")
#     print(f"这是路径dic_paths{type(dic_paths)}")
#
#
#
#     # dic = eval(dic[0]["expect_data"])
#
#     # reality = dic["contractTDBObjList"]
#
#     # print(reality)
#     from common.pre_solve2 import replace_parm_out
#     from common.gbase_client import GBbaseClient
#     # from common.pre_solve2 import replace_parm_out
#     db = GBbaseClient()
#
#     # #请求参数替换
#     from common import pre_solve2
#
#     data_pre = pre_solve2.replace_parm(dic[0] ,db)
#     print(f"替换后{data_pre}")
#     # 加密
#     from common import acrm_crypto_util
#
#     data_dic = acrm_crypto_util.encrypt_dic(data_pre, "dev")
#
#     print(f"替换并且加密的{data_dic}")
#     #请求
#     from common.config_http import ConfigHttp
#     ch = ConfigHttp(data_dic)
#     pre_res = ch.run()
#     print(f"这是返回结果{pre_res.json()}")
#     #
#     # # # #返回参数解密
#     pro_res_data = acrm_crypto_util.decode(pre_res.json(), "dev")
#     print(f"这是返回的解密参数{pro_res_data}")
#     pre_res_1 = pre_res.json()
#
#     #解密后data 重新组装到返回结果当中
#     pre_res_1['data'] = json.loads(pro_res_data)
#     #真实结果
#     res_data = pre_res_1['data']
#     replace_data= res_data["contractTDBObjList"]
#
#     print(f"这是替换后的结果__{pre_res_1}")
#     print(f"这是替换后的data结果{pre_res_1['data']}")
#
#     print(f"这是真实结果{replace_data}")
#
#     #组装预期结果
# # """     真实结果：replace_data = res_data
# #         预期结果：dic
# #         断言路径 ：dic_paths
# # """
#     print(f"类型{type(dic)}")
#
#     print(f"这是{dic}")
#     print(f"类型{type(replace_data)}")
#     print(f"这是{replace_data}")
#     dic = dic[0]
#     expect_data = replace_parm_out(dic, replace_data, db)
#     print(f"这是返回结果{expect_data}")



    #断言
    # """
    # 真实结果的data ：res_data
    # 预期结果的data  ：  except_data
    # 断言路径 ：except_paths
    # """
    # from common.assertx import check_paths_equal
    #
    # ok, report = check_paths_equal(
    #     expected=expect_data,
    #     actual=res_data,
    #     paths=dic_paths,
    #     mode="tolerant",     # 宽松：会做同值化 "2" == 2
    #     # raise_error=False    # 只打印，不抛
    #     raise_error=True
    # )
    # print(report)


#===================================================================================
    #断言
    # data_re = replace_parm_out(dic,res_data,db)

#================================测试==============================

    # print(data)
    # # print(type(data))
    # data = eval(data)
    # data_1 = data.get("data",{})
    # print(data_1)
    # print(all_data[3].get("expect",{}))
    # print(all_data[3]["expect"]["data"])
    # print(all_data[3])
    # print(f"📄 全部测试用例共 {len(all_data)} 条")
    # print(f"📄 全部测试用例共 {all_data[0]['extract']} 条")


    # # 按模块读取示例
    # login_data = rd.read_excel_by_name("login")
    # print(f"🔍 login模块用例共 {len(login_data)} 条")
    # #register
    # login_data = rd.read_excel_by_name("register")
    # print(f"🔍register模块用例共 {len(login_data)} 条")
    # #get_user_info
    # login_data = rd.read_excel_by_name("get_user_info")
    # print(f"🔍profile模块用例共 {len(login_data)} 条")
    # #get_product
    # login_data = rd.read_excel_by_name("get_product")
    # print(f"🔍get_product模块用例共 {len(login_data)} 条")
    # #submit_order
    # login_data = rd.read_excel_by_name("submit_order")
    # print(f"🔍submit_order模块用例共 {len(login_data)} 条")
    # #get_orders
    # login_data = rd.read_excel_by_name("get_orders")
    # print(f"🔍get_orders模块用例共 {len(login_data)} 条")
    # #update_user_info
    # login_data = rd.read_excel_by_name("update_user_info")
    # print(f"🔍update_user_info模块用例共 {len(login_data)} 条")

#=========================json===================================================================================================
    # print(f"📄 全部 YAML 用例数：{len(rd.read_json())}")

    # base_dir = os.path.dirname(os.path.dirname(__file__))
    # json_path = os.path.join(base_dir, "testdata", "expect.json")  #reality
    # with open(json_path, 'r', encoding='utf-8') as f:
    #     all_data = json.load(f)
    #
    # contractTDBObjList = all_data["contractTDBObjList"]
    # print(contractTDBObjList)
    # print(contractTDBObjList[0]["policyInfo"])
    # print(len(contractTDBObjList))


    # print(f"🔍 登录模块 YAML 用例：{rd.read_yaml_by_name('login')}")
    #
    # print(f"📄 全部 JSON 用例数：{len(rd.read_json())}")
    # print(f"🔍 注册模块 JSON 用例：{rd.read_json_by_name('register')}")
    #
    # print(f"📄 全部 EXCEL 用例数：{len(rd.read_excel())}")
    # print(f"🔍 订单模块 EXCEL 用例：{rd.read_excel_by_name('get_orders')}")

#=====================================yaml==================================================================================
    # print(f"📄 获取全部用例数：{len(rd.read_yaml())}")
    # #register
    # print(f"📄 获取全部用例===：{rd.read_yaml()[0]}")
    # print(f"🔍 获取register模块用例：{rd.read_yaml_by_name('register')}")
    # print(f"🔍 获取login模块用例：{rd.read_yaml_by_name('login')}")
    # print(f"🔍 获取profile模块用例：{rd.read_yaml_by_name('profile')}")
    # print(f"🔍 获取get_product模块用例：{rd.read_yaml_by_name('get_product')}")
    # print(f"🔍 获取submit_order模块用例：{rd.read_yaml_by_name('submit_order')}")
    # print(f"🔍 获取get_orders模块用例：{rd.read_yaml_by_name('get_orders')}")
    # print(f"🔍 获取update_user_info模块用例：{rd.read_yaml_by_name('update_user_info')}")
