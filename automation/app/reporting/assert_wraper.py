import functools
import allure
def allure_assertion():
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except AssertionError as e:
                # 把异常文本写入 Allure 测试报告
                allure.attach(str(e), "断言差异详情", allure.attachment_type.TEXT)
                raise      # ※再抛，保证用例标红
        return wrapper
    return deco