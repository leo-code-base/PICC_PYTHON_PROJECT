# -*- coding: utf-8 -*-
"""
@File    : uid.py
@Author  : XuMeng
@Created : 2026/3/5 13:30
@Desc    : 复合唯一ID:id -> xds

"""
from __future__ import annotations
from typing import Any, Dict

def normalize_uid(case:Dict[str,Any]) -> str:
    raw_id = case.get("id")
    xds = case.get("idx",case.get("idx",0))
    if raw_id is None:
        raise ValueError(f"case缺少字段id:{case}")
    nid = int(float(raw_id))
    return f"{nid}_{xds}"

if __name__ == '__main__':
    case = {'id': 0.0, 'title': '产品推荐人保微信小程序支付 服务接口-60', 'name': '_newportrait_prodrecommend_productrecommendwxxcxzhifusearch', 'method': 'post', 'path': '/newportrait/prodrecommend/productrecommendWxxcxZhiFuSearch', 'url': 'http://api.acrm.picc.cn:38480/newportrait/prodrecommend/productrecommendWxxcxZhiFuSearch', 'content_type': 'json', 'headers': {'Content-Type': 'application/json;charset=UTF-8', 'Accept': 'application/json,text/plain,*/*', 'Accept-Encoding': 'gzip,deflate', 'Accept-Language': 'zh-CN,zh;q=0.9', 'Connection': 'keep-alive'}, 'value': {'clientCallInfo': {'callclientSysCode': 'customer_segmentation', 'callInterfaceVersion': 'callInterfaceVersion', 'callclientSysName': 'ACRM系统', 'calledCustmerType': 'O', 'callSceneCode': 'S020229', 'callInterfaceDesc': 'ACRM系统Python测试'}, 'agentCode': '61000000', 'unionid': 'oZ49JuMl_iXnUs5qC17-Nkknwjzo', 'crtPayPrt': 'DAA'}, 'expect': {'status': 0, 'statusText': 'Success', 'message': 'Success', 'data': {}}, 'extract': {'ext_sql_1': "select a.AGENTCODE as agentCode, a.UNIONID as unionid, a.CRT_PAY_PRT as crtPayPrt from crmods.wxxcx_zhifu_recommend a where a.crt_pay_prt = 'DAA' and a.AGENTCODE is not null and a.UNIONID is not null and a.CRT_PAY_PRT is not null limit ${SIZE}"}, 'expect_data': {'exp_sql_1': "select unionid as unionId, agentcode as agentCode, crt_pay_prt as crtPayPrt, prp_rec_prt1 as prpRecPrt1, prp_rec_prt_nm1 as prpRecPrtNm1, prp_rec_prt_sr1 as prpRecPrtSr1, prp_rec_prt2 as prpRecPrt2, prp_rec_prt_nm2 as prpRecPrtNm2, prp_rec_prt_sr2 as prpRecPrtSr2, prp_rec_prt3 as prpRecPrt3, prp_rec_prt_nm3 as prpRecPrtNm3, prp_rec_prt_sr3 as prpRecPrtSr3, prp_rec_prt4 as prpRecPrt4, prp_rec_prt_nm4 as prpRecPrtNm4, prp_rec_prt_sr4 as prpRecPrtSr4, prp_rec_prt5 as prpRecPrt5, prp_rec_prt_nm5 as prpRecPrtNm5, prp_rec_prt_sr5 as prpRecPrtSr5, prp_rec_prt6 as prpRecPrt6, prp_rec_prt_nm6 as prpRecPrtNm6, prp_rec_prt_sr6 as prpRecPrtSr6 from CRMODS.WXXCX_ZHIFU_RECOMMEND a where a.unionid = '${UNIONID}' and a.agentcode = '${AGENTCODR}' and a.CRT_PAY_PRT = '${CRT_PAY_PRT}' and a.unionid is not null and a.agentcode is not null and a.crt_pay_prt is not null"}, 'interfaceUrl': 'http://api.acrm.picc.cn:38480/newportrait/prodrecommend/productrecommendWxxcxZhiFuSearch', 'xds': 0}
    c = normalize_uid(case)
    print(c)