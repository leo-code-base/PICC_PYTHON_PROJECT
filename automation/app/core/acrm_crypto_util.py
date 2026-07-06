    # file: acrm_crypto_util.py
import json
import base64
from typing import Any, Tuple, Union
from Crypto.Cipher import DES3
from Crypto.Util.Padding import pad, unpad
from automation.app.core.log import logger
from typing import Any, Optional, Union, Set
# ===== 环境配置（建议后面换成读取配置/环境变量） =====
def generate_iv(env: str) -> Tuple[str, str]:
    """env: 'dev' | 'pro'"""
    if env == 'dev':
        return '012acrm3', '2019ABCDACPortraitRMCust'        # IV(8B), Key(24B)
    else:
        return 'ac1rm9cp', '2019PiccACRMCustPortrait'        # IV(8B), Key(24B)

# ===== 基础加/解密（3DES-CBC + PKCS7 + Base64） =====
def encrypt_value(value: str, iv: str, key: str, encoding: str = 'utf-8') -> str:
    try:
        cipher = DES3.new(key=key.encode(encoding), mode=DES3.MODE_CBC, iv=iv.encode(encoding))
        ct = cipher.encrypt(pad(value.encode(encoding), DES3.block_size))
        return base64.b64encode(ct).decode(encoding)
    except Exception as e:
        # 需要严格失败就抛异常：raise
        env_label = '测试' if iv == '012acrm3' else '生产'
        return '加密错误！当前使用的是：' + env_label
def decrypt_value(value: str,  iv: str, key: str,encoding: str = 'utf-8') -> str:
    try:
        cipher = DES3.new(key=key.encode(encoding), mode=DES3.MODE_CBC, iv=iv.encode(encoding))
        pt = unpad(cipher.decrypt(base64.b64decode(value)), DES3.block_size)
        return pt.decode(encoding)
    except Exception:
        env_label = '测试' if iv == '012acrm3' else '生产'
        return '解密错误！当前使用的是：' + env_label
#原版
def encrypt_json(
    obj: Any,
    key: str,
    iv: str,
    current_key: Optional[str] = None,
    skip_keys: Set[str] = frozenset({'pageNo', 'pageSize'})
) -> Any:
    if isinstance(obj, dict):
        return {k: encrypt_json(v, key, iv, current_key=k, skip_keys=skip_keys) for k, v in obj.items()}
    if isinstance(obj, list):
        return [encrypt_json(i, key, iv, current_key=None, skip_keys=skip_keys) for i in obj]
    if isinstance(obj, str) and obj:
        if current_key in skip_keys:
            return obj
        return encrypt_value(obj, iv, key)   # 顺序：iv, key
    return obj

def decrypt_json(obj: Any, key: str, iv: str) -> Any:
    if isinstance(obj, dict):
        return {k: decrypt_json(v, key, iv) for k, v in obj.items()}
    if isinstance(obj, list):
        return [decrypt_json(i, key, iv) for i in obj]
    if isinstance(obj, str) and obj:
        # 你原来用 isdigit() 过滤数字，这个逻辑看业务：pageNo/pageSize 已经不加密了，其实这里可以不需要 isdigit
        return decrypt_value(obj, iv, key)
    return obj
# ===== 文本入口（自动识别 JSON 字符串） =====
def _is_json(text: str) -> bool:
    try:
        json.loads(text); return True
    except Exception:
        return False
def encrypt_text(text: str, iv: str, key: str) -> str:
    if _is_json(text):
        data = json.loads(text)
        return json.dumps(encrypt_json(data, key, iv), ensure_ascii=False)  # key, iv
    return encrypt_value(text, iv, key)
def decrypt_text(text: str, iv: str, key: str) -> str:
    if _is_json(text):
        data = json.loads(text)
        return json.dumps(decrypt_json(data, key, iv), ensure_ascii=False)  # key, iv
    return decrypt_value(text, iv, key)
#入参加密
import ast
def encrypt_dic(data_pre,env):
    if env == "dev":
        iv, key = generate_iv('dev')
    else:
        iv, key = generate_iv('pro')

    data_pre_value = data_pre["value"]
    # data_pre_value = data_pre

    payload = encrypt_json(data_pre_value, key,iv)
    data_pre["value"] = payload
    print(f"这是payload{payload}")
    return data_pre
#返参解密
def decode(data_pro,env):
    if env == "dev":
        iv, key = generate_iv('dev')
    else:
        iv, key = generate_iv('pro')

    data_pro_data = data_pro["data"]
    if data_pro_data == None:
        return None
    # logger.info(f"这是解密的data============:{data_pro_data}")

    payload = decrypt_text(data_pro_data, iv, key)

    data_pro["data"] = payload
    print(f"这是p{data_pro}")
    return data_pro

if __name__ == '__main__':
#===============================加密=================================================
    a = {
        "clientCallInfo": {
          "callclientSysCode": "customer_segmentation",
            "callInterfaceVersion": "customer_segmentation.0",
            "callclientSysName": "ACRM",
            "callSceneCode": "S020229",
             "calledCustmerType":"p",
            "callInterfaceDesc": "实时保单查询接口"
        },
        "identificationType": "01",
        "custName": "顾小五",
        "identificationNum": "210921199912225423",
        "holdingFlag":"0",
        "pageNo":1,
        "pageSize":50
      }
    iv,key = generate_iv('dev')
    print(f"这是iv{iv}")
    print(f"这是key{key}")
    b = encrypt_json(a,key,iv)
    print(b)