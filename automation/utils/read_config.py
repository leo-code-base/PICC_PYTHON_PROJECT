"""
创建一个类
customer_segmentation.定义初始化方法：
    customer_segmentation.customer_segmentation 获取配置文件路径
    customer_segmentation.2 实例化configparser类
    customer_segmentation.3 读取路径下的配置文件
2.定义一个对外的方法，获取某个section下所有option的值
    获取section下所有option的值


"""

import os
from configparser import ConfigParser

#
# 创建一个类
class ReadConfig:
    # customer_segmentation.定义初始化方法：
    def __init__(self):
        #     customer_segmentation.customer_segmentation 获取配置文件路径
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        base_dir_all = os.path.join(base_dir, "config")
        self.path = os.path.join(base_dir_all, "config.ini")
        # print(f"这是f{self.path}")
        #     customer_segmentation.2 实例化configparser类
        self.conf = ConfigParser()
        #     customer_segmentation.3 读取路径下的配置文件
        self.conf.read(self.path, encoding="utf-8")
    # 2.定义一个对外的方法，获取某个section下所有option的值
    def get_options(self,section):
        #     获取section下所有option的值
        return self.conf.items(section)
    #2.定义一个对外获取某个section下的option的值
    def get_option(self,section,option):
        return self.conf.get(section,option)
    def get_config(self,*args):
        # print(args)
        # print(args[0])
        if len(args) == 1:
            return self.conf.items(args[0])
        else:
            return self.conf.get(args[0],args[1])
if __name__ == '__main__':
    re = ReadConfig()
    # print(re.get_options("mysql"))
    # print(re.get_option("mysql","host"))
    # print(re.get_config("email","sender"))
    print(re.get_option("GBase","host"))
    # print(re.get_config("ReadFile","excel"))
    # print(re.get_config("HTTP","connect_timeout1"))

    # print(re.get_config("clientCallInfo","callclientSysCode"))
    # print(type(re.get_config("ReadFile","excel")))