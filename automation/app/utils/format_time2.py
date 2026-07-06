from datetime import datetime

def format_datetime_fields(data):
    """
    遍历 dict/list，发现 startDate/endDate 等字段是 datetime 对象，就转成字符串
    :param data: dict/list/其他
    :return: 转换后的数据
    """
    if isinstance(data, dict):
        new_dict = {}
        for k, v in data.items():
            if k in ("startDate", "endDate"):   # 你也可以扩展更多字段
                if isinstance(v, datetime):
                    new_dict[k] = v.strftime("%Y-%m-%d %H:%M:%S")
                elif isinstance(v, str):
                    # 如果是字符串，但格式不对，可以再判断一下
                    try:
                        # 尝试解析
                        dt = datetime.strptime(v, "%Y-%m-%d %H:%M:%S")
                        new_dict[k] = v  # 格式正确，不动
                    except ValueError:
                        # 格式不对，可以在这里定义你自己的处理逻辑
                        new_dict[k] = v
                else:
                    new_dict[k] = v
            else:
                new_dict[k] = format_datetime_fields(v)  # 递归处理子结构
        return new_dict

    elif isinstance(data, list):
        return [format_datetime_fields(item) for item in data]

    else:
        return data


# ==== 调试入口 ====
def main():
    sample = {
        "id": 1,
        "startDate": datetime(2024, 7, 24, 0, 0),
        "endDate": "2002-09-24 00:00:00",  # 已经是正确格式
        "nested": {
            "startDate": datetime(2025, 1, 1, 8, 30)
        }
    }

    print("替换前:", sample)
    new_data = format_datetime_fields(sample)
    print("替换后:", new_data)


if __name__ == "__main__":
    main()