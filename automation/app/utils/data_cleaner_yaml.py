import json
import yaml
from pathlib import Path


def clean_testcase(data: list) -> list:
    """
    清洗接口测试用例：
    - 去掉空 exp_sql
    - 统一 extract/expect_data 结构
    """
    cleaned = []

    for case in data:
        case = dict(case)

        # 清洗 extract（去掉空SQL）
        if "extract" in case and isinstance(case["extract"], dict):
            case["extract"] = {
                k: v for k, v in case["extract"].items()
                if v and str(v).strip()
            }

        # 清洗 expect_data
        if "expect_data" in case and isinstance(case["expect_data"], dict):
            case["expect_data"] = {
                k: v for k, v in case["expect_data"].items()
                if v and str(v).strip()
            }

        cleaned.append(case)

    return cleaned


def json_to_yaml_with_clean(json_path: str, yaml_path: str = None):
    json_file = Path(json_path)

    if yaml_path is None:
        yaml_path = json_file.with_suffix(".yaml")

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 自动清洗（适合你现在的框架）
    if isinstance(data, list):
        data = clean_testcase(data)

    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(
            data,
            f,
            allow_unicode=True,
            sort_keys=False,
            default_flow_style=False,
            width=120  # 防止SQL被强制换行
        )

    print(f"已清洗并转换为 YAML: {yaml_path}")


if __name__ == "__main__":
    json_to_yaml_with_clean("D:\PICC_PYTHON_PROJECT\data\data.json")
