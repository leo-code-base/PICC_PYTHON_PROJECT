import re
import json
from datetime import datetime
from decimal import Decimal

def convert_values(data):
    """
    递归处理 dict / list：
    - datetime.datetime 转成 "YYYY-MM-DD HH:MM:SS"
    - Decimal 转成 保留两位小数的字符串
    """
    if isinstance(data, dict):
        return {k: convert_values(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [convert_values(v) for v in data]
    elif isinstance(data, datetime):
        return data.strftime("%Y-%m-%d %H:%M:%S")
    elif isinstance(data, Decimal):
        return f"{data:.2f}"   # 保留两位小数
    else:
        # json.dumps(data, ensure_ascii=False, indent=2)
        return to_datetime_safe(data)

def to_datetime_safe(val):
    """把错误的 datetime.data 修正"""
    if isinstance(val, str) and "datetime.data" in val:
        # 提取参数并重建
        nums = re.findall(r"\d+", val)
        if nums:
            y, m, d, H, M, S = map(int, nums)
            return datetime(y, m, d, H, M, S)
    return val
def main():
    # sample = {
    #     'policyInfo': {
    #         'policyNo': 'PDAA202532040000000071',
    #         'startDate': datetime(2024, 7, 24, 0, 0),
    #         'endDate': datetime(2025, 7, 23, 23, 59, 59),
    #         'custTotInsamt': Decimal('1594.15'),
    #         'custTotInssum': Decimal('300000.00'),
    #         'riskCode': 'DAA',
    #         'riskName': '机动车商业保险产品',
    #         'makeCom': '11010710',
    #         'makeName': '北京市石景山支公司修理厂业务二部',
    #         'comCode': '11000000',
    #         'comName': '北京市石景山支公司修理厂业务二部',
    #         'ownerCode': '12134814',
    #         'handlerCodeUni': 'C110101287',
    #         'carDamageFlag': 'customer_segmentation',
    #         'jinhuiRescueFlag': 'customer_segmentation',
    #         'cnlCode': '11003L100015',
    #         'agentName': '北京众和永发汽车销售服务有限公司',
    #         'redrwStCode': '0',
    #         'redrwStName': '未退保',
    #         'signedDate': datetime(2025, 2, 18, 0, 0),
    #         'productCode': '11111111',
    #         'productName': 'testdelete',
    #         'cancelCode': '0',
    #         'propossalNo': 'TDAA202532040000000071',
    #         'renewFlag': '0',
    #         'personPremium': Decimal('200000.00'),
    #         'policyType': '99',
    #         'clauseType': '01',
    #         'payTimes': '0',
    #         'underWriteFlag': '01',
    #         'coinsFlag': '00',
    #         'internetCode': '2',
    #         'otherPolicyName': '2',
    #         'clauseFlag': 'customer_segmentation',
    #         'platformcode': '顾小五'
    #     }
    # }
    # # sample = {'vehicleBObj': {'platenumber': '京MEX325', 'engineNo': 'S61541', 'frameNo': 'LCD911T28D1704876', 'vinNum': 'LCD911T28D1704876', 'beginregisterDate': datetime(2019, customer_segmentation, 17, 0, 0), 'newcarPurchageprice': '7000.00', 'seatNum': '5', 'useCharacteristicCodeType': '211', 'useCharacteristicCodeValue': '212', 'brandCode': 'HQA', 'brandCodeName': '红旗', 'carType': 'HQABDD0110', 'carTypeName': 'HQABDD0110', 'vehicleTypeCodeName': 'A01', 'vhclTpCodeType': 'A01', 'licenseFlag': 'customer_segmentation'}}
    sample = {'vehicleBObj': {'platenumber': '京MEX325', 'engineNo': 'S61541', 'frameNo': 'LCD911T28D1704876',
                     'vinNum': 'LCD911T28D1704876', 'beginregisterDate': datetime.data(2019, 1, 17, 0, 0, 0),
                     'newcarPurchageprice': '7000.00', 'seatNum': '5', 'useCharacteristicCodeType': '211',
                     'useCharacteristicCodeValue': '212', 'brandCode': 'HQA', 'brandCodeName': '红旗',
                     'carType': 'HQABDD0110', 'carTypeName': 'HQABDD0110', 'vehicleTypeCodeName': 'A01',
                     'vhclTpCodeType': 'A01', 'licenseFlag': 'customer_segmentation'}}
    # sample = {'policyInfo': {'policyNo': 'PDAA202532040000000071', 'startDate': datetime.datetime(2024, 7, 24, 0, 0),
    #                          'endDate': datetime.datetime(2025, 7, 23, 23, 59, 59), 'custTotInsamt': Decimal('1594.15'),
    #                          'custTotInssum': Decimal('300000.00'), 'riskCode': 'DAA', 'riskName': '机动车商业保险产品',
    #                          'makeCom': '11010710', 'makeName': '北京市石景山支公司修理厂业务二部',
    #                          'comCode': '11000000', 'comName': '北京市石景山支公司修理厂业务二部',
    #                          'ownerCode': '12134814', 'handlerCodeUni': 'C110101287', 'carDamageFlag': 'customer_segmentation',
    #                          'jinhuiRescueFlag': 'customer_segmentation', 'cnlCode': '11003L100015',
    #                          'agentName': '北京众和永发汽车销售服务有限公司', 'redrwStCode': '0',
    #                          'redrwStName': '未退保', 'signedDate': datetime.datetime(2025, 2, 18, 0, 0),
    #                          'productCode': '11111111', 'productName': 'testdelete', 'cancelCode': '0',
    #                          'propossalNo': 'TDAA202532040000000071', 'renewFlag': '0',
    #                          'personPremium': Decimal('200000.00'), 'policyType': '99', 'clauseType': '01',
    #                          'payTimes': '0', 'underWriteFlag': '01', 'coinsFlag': '00', 'internetCode': '2',
    #                          'otherPolicyName': '2', 'clauseFlag': 'customer_segmentation', 'platformcode': '顾小五'}}
    # sample = {'vehicleBObj': {'platenumber': '京MDX324', 'engineNo': 'S54281', 'frameNo': 'LCD911T27D1694875',
    #                  'vinNum': 'LCD911T27D1694875', 'beginregisterDate': 'datetime(2020, 12, 24, 0, 0, 0)',
    #                  'newcarPurchageprice': '6000.00', 'seatNum': '5', 'useCharacteristicCodeType': '111',
    #                  'useCharacteristicCodeValue': '出租、租赁', 'brandCode': 'BTA', 'brandCodeName': '本田',
    #                  'carType': 'BTAAKD0025', 'carTypeName': 'BTAAKD0025', 'vehicleTypeCodeName': 'A01',
    #                  'vhclTpCodeType': 'A01', 'licenseFlag': 'customer_segmentation'}}

    converted = convert_values(sample)
    print(json.dumps(converted, ensure_ascii=False, indent=2))
    # print(converted)

if __name__ == "__main__":
    main()