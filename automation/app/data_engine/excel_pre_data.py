import copy
from automation.app.data_engine.read_data import ReadData
from automation.app.data_engine.pre_solve2 import replace_parm,replace_token
from automation.app.core.log import logger
from automation.app.adapters.gbase_client import GBbaseClient #测试用例预处理

#这是  可以通过SIZE的长度，增加测试用例。
class ExcelPreData:
    def __init__(self,case_id_num_begin,case_id_num_end):
        self.case_id_num_begin = case_id_num_begin
        self.case_id_num_end = case_id_num_end
    def replace_encry_limit(self):
        from automation.app.data_engine.read_config import ReadConfig
        rc = ReadConfig()
        rd = ReadData()
        try:
            if ".yaml" == rc.get_config("PATH_FILE","file_name")[-5:]:
                # 读取yaml文档
                print(f'读取的是yaml文件：{rc.get_config("PATH_FILE","file_name")}')
                logger.info(f'读取的是yaml文件：{rc.get_config("PATH_FILE","file_name")}')
                test_data = rd.read_yaml()

            elif ".xls" == rc.get_config("PATH_FILE","file_name")[-4:]:
                # 读取excel文档
                print(f'读取的是excel文件：{"data.xls" == rc.get_config("PATH_FILE","file_name")}')
                logger.info(f'读取的是excel文件：{rc.get_config("PATH_FILE","file_name")}')
                test_data = rd.read_excel()
            elif ".json" == rc.get_config("PATH_FILE","file_name")[-5:]:
                # 读取json文档
                print(f'读取的是json文件：{rc.get_config("PATH_FILE","file_name")}')
                logger.info(f'读取的是excel文件：{rc.get_config("PATH_FILE","file_name")}')
                test_data = rd.read_json()
                print(f"这是{test_data}")

        except Exception as e:
            # print(f"读取测试用例文档失败！，请检查config.ini的ReadFile的参数设置,这是ReadFile当前读取配置信息：{rc.get_options('ReadFile')}，\n报错信息：{e}")
            print(f"读取测试用例文档失败！，请检查config.ini的ReadFile的参数设置,这是ReadFile当前读取配置信息：{rc.get_options('PATH_FILE')}，\n报错信息：{e}")

        test_data_acrm_black = test_data[self.case_id_num_begin:self.case_id_num_end]
        print(f"这是什么类型{type(test_data_acrm_black)}")
        print(f"打印{test_data_acrm_black}")
        print(f"打印{len(test_data_acrm_black)}")
        all_list = []
        for dic_num in test_data_acrm_black:
            #添加config 里面的touken
            print(f"这是我的数据{dic_num}")
            print(f"这是什么？{type(dic_num)}")
            dic_module = copy.deepcopy(dic_num)
            db_limit = GBbaseClient()
            print(f"这是11{dic_num['extract']}")
            print(f"这是11{type(dic_num['extract'])}")
            #替换入参
            # if dic_num.get("extract",{}) != {}:
            if dic_num["extract"] != "":
                print("进来了吗")
                print(f"这是11{dic_num['extract']}")
                dic_pre_para_list = replace_parm(dic_num, db_limit)
            else:
                print(f"直接返回了")
                j = 0
                for i in test_data_acrm_black:
                    print(f"这是第一个：{i}")
                    test_data_acrm_black[j] = replace_token(i)
                    j += 1
                    # replace_token(i)
                return test_data_acrm_black
            print(f"这是dic_list{dic_pre_para_list}")
            print(f"这是dic_pre_para_list:{dic_pre_para_list}")
            dic_limit_list = []

            for i,pre_para in enumerate(dic_pre_para_list):
                print(f"这是i{i}")
                dic_module['value'] = pre_para
                # dic_module['name'] = i
                dic_module['idx'] = i
                print(f"这是替换后的入参【{dic_module['name']}】：{dic_module['value']}")
                dic_limit_list.append(copy.deepcopy(dic_module))
                print(f"这是内层的dic_limit:{pre_para}")
            print(f"这是内层的limit_list:{dic_limit_list}")
            print(f"这是内层的limit_list长度:{len(dic_limit_list)}")
            all_list.extend(copy.deepcopy(dic_limit_list))
        print(f"这是all_list的长度:{len(all_list)}")
        print(f"这是all_list:{all_list}")

        print(f"这是什么类型1{type(all_list)}")
        # for j in all_list:
        #     print(f"这是{j}")
        jj = 0
        for i in all_list:
            print(f"这是第一个：{i}")
            all_list[jj] = replace_token(i)
            jj+=1
        return all_list

if __name__ == '__main__':
    print(ExcelPreData(2, 3).replace_encry_limit())



# # -*- coding: utf-8 -*-
#
# import copy
#
# from automation.app.data_engine.read_data import ReadData
# from automation.app.data_engine.pre_solve2 import replace_parm, replace_token
# from automation.app.core.log import logger
# from automation.app.adapters.gbase_client import GBbaseClient
#
#
# class ExcelPreData:
#     def __init__(self, case_id_num_begin, case_id_num_end):
#         self.case_id_num_begin = case_id_num_begin
#         self.case_id_num_end = case_id_num_end
#
#     def _read_test_data(self):
#         """统一读取测试数据"""
#         from automation.app.data_engine.read_config import ReadConfig
#
#         rc = ReadConfig()
#         rd = ReadData()
#         file_name = rc.get_config("PATH_FILE", "file_name")
#
#         try:
#             if file_name == "data.yaml":
#                 print(f"读取的是yaml文件：{file_name}")
#                 logger.info(f"读取的是yaml文件：{file_name}")
#                 return rd.read_yaml()
#
#             elif file_name == "data.xls":
#                 print(f"读取的是excel文件：{file_name}")
#                 logger.info(f"读取的是excel文件：{file_name}")
#                 return rd.read_excel()
#
#             elif file_name == "data.json":
#                 print(f"读取的是json文件：{file_name}")
#                 logger.info(f"读取的是json文件：{file_name}")
#                 return rd.read_json()
#
#             else:
#                 raise ValueError(f"不支持的测试数据文件类型: {file_name}")
#
#         except Exception as e:
#             print(
#                 f"读取测试用例文档失败！请检查 config.ini 的 PATH_FILE 配置。"
#                 f"当前配置：{rc.get_options('PATH_FILE')}，报错信息：{e}"
#             )
#             logger.exception("读取测试用例文档失败")
#             raise
#
#     @staticmethod
#     def _has_extract(case_dict):
#         """判断当前用例是否需要做参数展开"""
#         extract_val = case_dict.get("extract")
#         return extract_val not in ("", None, {}, [])
#
#     def replace_encry_limit(self):
#         """预处理测试数据：
#         1. 读取数据
#         2. 根据切片范围取用例
#         3. 有 extract 的做参数展开
#         4. 所有结果统一 replace_token
#         """
#         test_data = self._read_test_data()
#
#         # 先切片
#         test_data_slice = test_data[self.case_id_num_begin:self.case_id_num_end]
#
#         print(f"切片后的类型: {type(test_data_slice)}")
#         print(f"切片后的数据: {test_data_slice}")
#         print(f"切片后的数量: {len(test_data_slice)}")
#
#         all_list = []
#         db_limit = GBbaseClient()
#
#         for index, dic_num in enumerate(test_data_slice):
#             print(f"\n===== 开始处理第 {index} 条数据 =====")
#             print(f"原始数据: {dic_num}")
#
#             # 每次都深拷贝，防止污染原始数据
#             dic_module = copy.deepcopy(dic_num)
#
#             try:
#                 if self._has_extract(dic_num):
#                     print("当前用例存在 extract，开始做参数替换展开")
#                     print(f"extract 内容: {dic_num.get('extract')}")
#
#                     dic_pre_para_list = replace_parm(dic_num, db_limit)
#                     print(f"replace_parm 结果: {dic_pre_para_list}")
#
#                     dic_limit_list = []
#
#                     for i, pre_para in enumerate(dic_pre_para_list):
#                         temp_case = copy.deepcopy(dic_module)
#                         temp_case["value"] = pre_para
#                         temp_case["idx"] = i
#
#                         # token 替换放在最终入列表前做
#                         temp_case = replace_token(temp_case)
#
#                         dic_limit_list.append(temp_case)
#
#                         print(f"展开后的第 {i} 条: {temp_case}")
#
#                     all_list.extend(dic_limit_list)
#                     print(f"当前用例展开后数量: {len(dic_limit_list)}")
#
#                 else:
#                     print("当前用例没有 extract，直接替换 token 后加入结果集")
#
#                     temp_case = copy.deepcopy(dic_module)
#                     temp_case["idx"] = 0
#                     temp_case = replace_token(temp_case)
#
#                     all_list.append(temp_case)
#                     print(f"直接加入的用例: {temp_case}")
#
#             except Exception as e:
#                 logger.exception(f"处理测试用例失败，case={dic_num}")
#                 raise RuntimeError(f"处理测试用例失败，case={dic_num}，错误：{e}") from e
#
#         print("\n===== 全部处理完成 =====")
#         print(f"最终 all_list 数量: {len(all_list)}")
#         print(f"最终 all_list 内容: {all_list}")
#         print(f"最终 all_list 类型: {type(all_list)}")
#
#         return all_list
#
#
# if __name__ == '__main__':
#     result = ExcelPreData(2, 3).replace_encry_limit()
#     print("最终返回结果：")
#     for i, item in enumerate(result):
#         print(f"{i} -> {item}")