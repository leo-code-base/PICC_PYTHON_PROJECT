
import json
import datetime              # ✅ 用模块导入，保留 datetime.date 可用
from decimal import Decimal

def convert_values(data):
    """
    递归处理 dict / list：
    - datetime.datetime / datetime.date -> "YYYY-MM-DD HH:MM:SS"
    - Decimal -> 保留两位小数的字符串
    """
    if isinstance(data, dict):
        return {k: convert_values(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [convert_values(v) for v in data]
    # 先判断 datetime.datetime
    elif isinstance(data, datetime.datetime):
        # return data.strftime("%Y-%m-%d %H:%M:%S")
        return data.strftime("%Y-%m-%d")
    # 再判断 datetime.date（注意：datetime 是 date 的子类，顺序不能反）
    elif isinstance(data, datetime.date):
        dt = datetime.datetime.combine(data, datetime.time.min)
        # return dt.strftime("%Y-%m-%d %H:%M:%S")
        return dt.strftime("%Y-%m-%d")
    elif isinstance(data, Decimal):
        return f"{data:.2f}"
    else:
        return data

def main():


    raw_str = [{'customerCode': '10000000000017', 'startYear': 2024.0, 'carPrebusinessdesc': '车损+三者300万+主险不计免赔+车上人员+交强险', 'carSumpremium': Decimal('3855.00'), 'carSettledloss': Decimal('0.0000'), 'carOutstandloss': Decimal('0.0000'), 'prpPrebusinessdesc': '驾意险298.3元 ,EBS20241020-20251019', 'prpSumpremium': Decimal('298.30'), 'prpSettledloss': Decimal('0.0000'), 'prpOutstandloss': Decimal('0.0000'), 'provComcode': '33000000', 'opType': 'I', 'timeStamp': datetime.date(2025, 1, 24), 'loadTime': datetime.datetime(2025, 1, 25, 14, 5, 2), 'sumpaid': None, 'carLossRation': '0.00%', 'prpLossRation': '0.00%'}, {'customerCode': '10000000000017', 'startYear': 2023.0, 'carPrebusinessdesc': '车损+三者300万+主险不计免赔+车上人员+交强险', 'carSumpremium': Decimal('3521.15'), 'carSettledloss': Decimal('0.0000'), 'carOutstandloss': Decimal('0.0000'), 'prpPrebusinessdesc': '驾意险298.3元 ,EBS20231020-20241019', 'prpSumpremium': Decimal('298.30'), 'prpSettledloss': Decimal('0.0000'), 'prpOutstandloss': Decimal('0.0000'), 'provComcode': '33000000', 'opType': 'I', 'timeStamp': datetime.date(2025, 1, 24), 'loadTime': datetime.datetime(2025, 1, 25, 14, 5, 2), 'sumpaid': None, 'carLossRation': '0.00%', 'prpLossRation': '0.00%'}, {'customerCode': '10000000000017', 'startYear': 2022.0, 'carPrebusinessdesc': '车损+三者200万+主险不计免赔+车上人员+交强险', 'carSumpremium': Decimal('4356.55'), 'carSettledloss': Decimal('0.0000'), 'carOutstandloss': Decimal('0.0000'), 'prpPrebusinessdesc': '驾意险294.05元 ,EBS20221020-20231019', 'prpSumpremium': Decimal('294.05'), 'prpSettledloss': Decimal('0.0000'), 'prpOutstandloss': Decimal('0.0000'), 'provComcode': '33000000', 'opType': 'I', 'timeStamp': datetime.date(2025, 1, 24), 'loadTime': datetime.datetime(2025, 1, 25, 14, 5, 2), 'sumpaid': None, 'carLossRation': '0.00%', 'prpLossRation': '0.00%'}]


    converted = convert_values(raw_str)
    print(json.dumps(converted, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()