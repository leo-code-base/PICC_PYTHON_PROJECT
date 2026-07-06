# -*- coding: utf-8 -*-
"""
@File    : token_store.py
@Author  : XuMeng
@Created : 2026/4/7 13:39
@Desc    :

"""
import configparser
import os.path

from automation.app.data_engine.read_config import ReadConfig
CONFIG_PATH = r"D:\PICC_PYTHON_PROJECT_1\automation\config\token.ini"
def save_token_to_ini(token:str):
    config = configparser.ConfigParser()
    config.read(CONFIG_PATH,encoding="utf-8")
    print(f"这是{config.has_section('ACCOUNT_TOKEN')}")
    if not config.has_section("ACCOUNT_TOKEN"):
        config.add_section("ACCOUNT_TOKEN")
    config.set("ACCOUNT_TOKEN","cptjtoken",token or "")
    with open(CONFIG_PATH,"w",encoding="utf-8") as f:
        config.write(f)
def get_token_from_ini():
    config = configparser.ConfigParser()
    if not os.path.exists(CONFIG_PATH):
        return ""
    config.read(CONFIG_PATH,encoding="utf-8")
    return config.get("ACCOUNT_TOKEN","cptjtoken",fallback="")
def clear_token_to_ini():
    save_token_to_ini("")
if __name__ == '__main__':
    # save_token_to_ini("123456")
    print(get_token_from_ini())
    # save_token_to_ini("")
