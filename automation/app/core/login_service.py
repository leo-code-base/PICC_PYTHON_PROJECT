# -*- coding: utf-8 -*-
"""
@File    : login_service.py
@Author  : XuMeng
@Created : 2026/4/7 17:01
@Desc    :

"""
import json
import requests

from automation.app.core.token_store import save_token_to_ini
from automation.app.data_engine.excel_pre_data import ExcelPreData
import json
# =================excel=======================================================================================================

data = ExcelPreData(0, 1).replace_encry_limit()
for i in data:
    data = i
print(type(data))
url = data.get("interfaceUrl")
print(f"这是url的类型：{url}")
header = data.get("header")
print(f"这是header的类型：{header}")
print(f"这是header的类型{type(header)}")
payload = json.loads(data.get("value"))
print(f"这是payload的类型{payload}")
print(f"这是payload的类型{type(payload)}")


def login_and_save_token():

    resp = requests.post(url=url,headers=header,json=payload,timeout=200)

    if resp.status_code != 200:
        raise AssertionError(f"登录失败：{resp.status_code},{resp.text}")
    token = resp.headers.get("cptjtoken")

    if not token:
        raise  AssertionError(f"登录成功，但是没有拿到cptjtoken")
    save_token_to_ini(token)
    print(f"登录成功，token已经写入：{token}")
if __name__ == '__main__':
    login_and_save_token()