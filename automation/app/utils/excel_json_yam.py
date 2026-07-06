from common.read_data import ReadData
from common.data_cleaner import build_testcases_to_json
from common.data_cleaner_yaml import json_to_yaml_with_clean
if __name__ == '__main__':
    rd = ReadData()
    #=================excel=======================================================================================================
    # #打印全部
    all_data = rd.read_excel()
    print(all_data)
    # #excel转化json
    build_testcases_to_json(all_data)

    #json 转化 yaml

    # json_to_yaml_with_clean("D:\PICC_PYTHON_PROJECT\data\data.json")