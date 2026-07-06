# -*- coding: utf-8 -*-
"""
@File    : runtime_context.py
@Author  : XuMeng
@Created : 2026/4/9 15:58
@Desc    :

"""
import  json
import os

CF = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
CONTEXT_FILE = os.path.join(CF,"artifacts\cache","runtime_context.json")
print(f"{CONTEXT_FILE}")
print(f"{CF}")

# # CONTEXT_FILE = "artifacts\cache\runtime_context.json"
# def load_context():
#     if not os.path.exists(CONTEXT_FILE):
#         return {}
#     with open(CONTEXT_FILE,"r",encoding="utf-8") as f:
#         return json.load(f)
# def save_context(data):
#     os.makedirs(os.path.dirname(CONTEXT_FILE),exist_ok=True)
#
#     with open(CONTEXT_FILE,"w",encoding="utf-8") as f:
#         json.dump(data,f,ensure_ascii=False,indent=2)
#
# def set_context(key,value):
#     context = load_context()
#     context[key] = value
#     save_context(context)
# def get_context(key,default = None):
#     context = load_context()
#     return context.get(key,default)
import json
import os


class RuntimeContext:
    CF = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    FILE_PATH = os.path.join(CF, "artifacts\cache", "runtime_context.json")
    print(f"{CONTEXT_FILE}")
    print(f"{CF}")

    @classmethod
    def load(cls):
        os.makedirs(os.path.dirname(cls.FILE_PATH), exist_ok=True)

        if not os.path.exists(cls.FILE_PATH):
            cls.save({})
            return {}

        if os.path.getsize(cls.FILE_PATH) == 0:
            cls.save({})
            return {}

        try:
            with open(cls.FILE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            cls.save({})
            return {}

    @classmethod
    def save(cls, data):
        os.makedirs(os.path.dirname(cls.FILE_PATH), exist_ok=True)

        with open(cls.FILE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
#写入
    @classmethod
    def set(cls, key, value):
        data = cls.load()
        data[key] = value
        cls.save(data)
# 获取
    @classmethod
    def get(cls, key, default=None):
        data = cls.load()
        return data.get(key, default)
#清空
    @classmethod
    def clear(cls):
        cls.save({})



if __name__ == '__main__':
    # set_context("token","77889")
    # set_context("sceneID","1-2")
    # sceneID = get_context("sceneID")
    # print(f"这是{sceneID}")
    #清空上下文
    RuntimeContext.clear()
    #设置值
    RuntimeContext.set("sceneID","1-2222")

    #获取值
    sceneID = RuntimeContext.get("sceneID")

    print(f"这是sceneID:{sceneID}")


    #查看完整上下文

    print(RuntimeContext.load())
