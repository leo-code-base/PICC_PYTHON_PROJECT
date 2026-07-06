# import json
# import ast
# import re
# from pathlib import Path
#
#
# def clean_string_keep_placeholder(value: str):
#     """
#     清洗脏字符，但保留 ${占位符}
#     适用于Excel接口自动化用例
#     """
#     if not isinstance(value, str):
#         return value
#
#     # customer_segmentation. 保护占位符（核心！）
#     placeholders = re.findall(r"\$\{.*?\}", value)
#     placeholder_map = {}
#
#     for i, ph in enumerate(placeholders):
#         key = f"__PLACEHOLDER_{i}__"
#         placeholder_map[key] = ph
#         value = value.replace(ph, key)
#
#     # 2. 清洗脏字符
#     value = value.strip()
#     value = value.replace('"""', '').replace("'''", '')
#     value = re.sub(r'[\n\r\t]', '', value)
#     value = re.sub(r'\s{2,}', ' ', value)
#
#     # 3. 还原占位符
#     for key, ph in placeholder_map.items():
#         value = value.replace(key, ph)
#
#     return value
#
#
# def safe_parse_keep_placeholder(value):
#     """
#     安全解析 JSON / dict 字符串
#     并保留 ${变量} 占位符
#     """
#     if not value:
#         return {}
#
#     if isinstance(value, (dict, list)):
#         return value
#
#     if isinstance(value, str):
#         value = clean_string_keep_placeholder(value)
#
#         # 不是json结构直接返回
#         if not (value.startswith("{") or value.startswith("[")):
#             return value
#
#         # 优先标准 JSON
#         try:
#             return json.loads(value)
#         except Exception:
#             pass
#
#         # 兼容 Excel 单引号 dict
#         try:
#             return ast.literal_eval(value)
#         except Exception:
#             # 兜底：不破坏原始数据（保险项目很重要）
#             return value
#
#     return value
#
#
# def build_testcases_to_json(case_list, output_file="data/data.json"):
#     """
#     Excel列表用例 → 清洗 → 转标准JSON文件
#     （保留占位符版本，适配接口自动化框架）
#     """
#     new_cases = []
#
#     for case in case_list:
#         clean_case = {
#             "id": case.get("id"),
#             "title": clean_string_keep_placeholder(case.get("title")),
#             "name": clean_string_keep_placeholder(case.get("name")),
#             "method": clean_string_keep_placeholder(case.get("method")),
#             "path": clean_string_keep_placeholder(case.get("path")),
#             "url": clean_string_keep_placeholder(case.get("interfaceUrl")),
#             "content_type": clean_string_keep_placeholder(case.get("contentType")),
#
#             # 核心字段（自动清洗+解析）
#             "headers": safe_parse_keep_placeholder(case.get("header")),
#             "body": safe_parse_keep_placeholder(case.get("value")),
#             "expect": safe_parse_keep_placeholder(case.get("expect")),
#             "extract": safe_parse_keep_placeholder(case.get("extract")),
#             "expect_data": safe_parse_keep_placeholder(case.get("expect_data")),
#         }
#
#         new_cases.append(clean_case)
#
#     # 写入JSON文件（格式化，方便调试和Allure展示）
#     Path(output_file).parent.mkdir(parents=True, exist_ok=True)
#     with open(output_file, "w", encoding="utf-8") as f:
#         json.dump(new_cases, f, ensure_ascii=False, indent=2)
#
#     print(f" 用例已清洗并生成: {output_file}")

#================================================================================================================

import json
import ast
import re
from pathlib import Path
from typing import Any, Dict

PLACEHOLDER_PATTERN = re.compile(r"\$\{.*?\}")


def _protect_placeholders(text: str):
    """把 ${...} 临时替换成 token，避免清洗/解析过程误伤"""
    placeholders = PLACEHOLDER_PATTERN.findall(text)
    if not placeholders:
        return text, {}

    placeholder_map = {}
    for i, ph in enumerate(placeholders):
        token = f"__PLACEHOLDER_{i}__"
        placeholder_map[token] = ph
        text = text.replace(ph, token)
    return text, placeholder_map


def _restore_placeholders(text: str, placeholder_map: Dict[str, str]):
    for token, ph in placeholder_map.items():
        text = text.replace(token, ph)
    return text


def clean_string_keep_placeholder(
    value: Any,
    *,
    remove_triple_quotes: bool = True,
    remove_newlines: bool = True
):
    # """
    # 清洗脏字符，但保留 ${占位符}
    #
    # remove_triple_quotes:
    #   - True: 去掉 """ 或 '''（适合 header/body/expect 这类 JSON 字段）
    #   - False: 保留三引号（必须给 extract/expect_data 用，否则多行SQL会被破坏）
    #
    # remove_newlines:
    #   - True: 去掉 \n \r \t（更“干净”，适合 header/body/expect）
    #   - False: 保留 \n（更适合多行SQL可读性；但我们会在解析成 dict 后再“定向清洗 SQL 值”）
    # """
    if not isinstance(value, str):
        return value

    text = value.strip()

    # 保护占位符
    text, ph_map = _protect_placeholders(text)

    if remove_triple_quotes:
        text = text.replace('"""', '').replace("'''", '')

    if remove_newlines:
        text = re.sub(r"[\n\r\t]", "", text)
    else:
        text = text.replace("\r", "").replace("\t", "")

    # 压缩连续空格
    text = re.sub(r"\s{2,}", " ", text)

    # 还原占位符
    text = _restore_placeholders(text, ph_map)
    return text


def safe_parse_json(value: Any):
    """
    用于 header/body/expect 这类字段：
    - 优先解析成 dict/list
    - 解析失败则保留原文本
    """
    if value is None or value == "":
        return {}

    if isinstance(value, (dict, list)):
        return value

    if not isinstance(value, str):
        return value

    text = clean_string_keep_placeholder(value, remove_triple_quotes=True, remove_newlines=True)

    # 非 JSON/DICT 字符串，直接返回
    if not (text.startswith("{") or text.startswith("[")):
        return text

    # 优先 json
    try:
        return json.loads(text)
    except Exception:
        pass

    # 再尝试 python dict/list（Excel 里经常是单引号）
    try:
        return ast.literal_eval(text)
    except Exception:
        return text


def normalize_sql_string_keep_placeholder(sql: str) -> str:
    """
    专门清洗 SQL 字符串（dict 里的 value）：
    - 去掉 \n \r \t（用空格替代，避免 from + table 粘连）
    - 多空格压成单空格
    - 保留 ${占位符}
    """
    if not isinstance(sql, str):
        return sql

    text, ph_map = _protect_placeholders(sql)

    # 把换行/制表符替换成空格更安全
    text = re.sub(r"[\n\r\t]+", " ", text)

    # 压缩多余空格
    text = re.sub(r"\s{2,}", " ", text).strip()

    text = _restore_placeholders(text, ph_map)
    return text


def normalize_sql_values_in_dict(d: Dict[str, Any]) -> Dict[str, Any]:
    """
    遍历 dict，把里面的字符串 value 统一做 SQL 一行化
    """
    if not isinstance(d, dict):
        return d

    new_d = {}
    for k, v in d.items():
        if isinstance(v, str):
            new_d[k] = normalize_sql_string_keep_placeholder(v)
        else:
            new_d[k] = v
    return new_d


def force_dict_keep_content(value: Any, *, field_name: str = "extract"):
    """
    专门用于 extract / expect_data：
    - 目标：最终一定返回 dict
    - 关键：保留三引号（多行SQL需要）
    - 解析失败：不再吞成 {}，而是用 __raw__ 保存原值，方便排查
    - 解析成功：会把 dict 的 SQL value 做“去换行+压空格”
    """
    if value is None or value == "":
        return {}

    if isinstance(value, dict):
        return normalize_sql_values_in_dict(value)

    if not isinstance(value, str):
        return {"__raw__": value, "__error__": f"{field_name} is not str/dict"}

    # ⚠️ 这里必须保留三引号 + 可保留换行（后续会在 dict value 层做定向清洗）
    raw = clean_string_keep_placeholder(value, remove_triple_quotes=False, remove_newlines=False)

    if raw.strip() == "{}":
        return {}

    # 先试 json（少数情况可能是标准json）
    try:
        obj = json.loads(raw)
        if isinstance(obj, dict):
            return normalize_sql_values_in_dict(obj)
    except Exception:
        pass

    # 再试 python dict（你这个场景最常见）
    try:
        obj = ast.literal_eval(raw)
        if isinstance(obj, dict):
            return normalize_sql_values_in_dict(obj)
        return {"__raw__": raw, "__parsed__": obj, "__warn__": f"{field_name} parsed but not dict"}
    except Exception as e:
        return {"__raw__": raw, "__error__": f"{type(e).__name__}: {e}"}


def build_testcases_to_json(case_list, output_file: str = "data/data.json"):
    """
    Excel列表用例 → 清洗 → 生成 data.json
    - headers/body/expect：尽量转 dict/list
    - extract/expect_data：强制 dict + dict 内 SQL 去换行/压空格 + 保留占位符
    """
    new_cases = []

    for case in case_list:
        clean_case = {
            "id": case.get("id"),
            "title": clean_string_keep_placeholder(case.get("title")),
            "name": clean_string_keep_placeholder(case.get("name")),
            "method": clean_string_keep_placeholder(case.get("method")),
            "path": clean_string_keep_placeholder(case.get("path")),
            # "url": clean_string_keep_placeholder(case.get("interfaceUrl")),
            "contentType": clean_string_keep_placeholder(case.get("contentType")),

            "header": safe_parse_json(case.get("header")),
            "value": safe_parse_json(case.get("value")),
            "expect": safe_parse_json(case.get("expect")),

            # ⭐ 关键字段：强制 dict 且不丢内容
            "extract": force_dict_keep_content(case.get("extract"), field_name="extract"),
            "expect_data": force_dict_keep_content(case.get("expect_data"), field_name="expect_data"),
        }

        new_cases.append(clean_case)

    # 固定输出到项目根目录 /data/data.json（不随运行目录漂移）
    base_dir = Path(__file__).resolve().parent.parent
    out_path = (base_dir / output_file).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(new_cases, f, ensure_ascii=False, indent=2)

    print(f"✅ data.json 生成成功: {out_path}")
    return out_path