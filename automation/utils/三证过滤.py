#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import re
from typing import Optional, Set, Tuple

# ==========================================================
# customer_segmentation) 姓名规则：纯中文 / 纯英文（可配置）
# ==========================================================
# RE_ZH = re.compile(r'^[\u4e00-\u9fff]+$')
RE_ZH = re.compile(r'^[\u4e00-\u9fff]+(?:[·•・][\u4e00-\u9fff]+)*$')

# 英文：允许空格、点、连字符、撇号（如：Jack Ma / O'Neil / Jean-Luc / A.B.）
RE_EN = re.compile(r"^[A-Za-z]+([ .'-][A-Za-z]+)*$")

def detect_name_lang(name: str) -> str:
    """返回: zh / en / other"""
    if not name:
        return "other"
    s = name.strip()
    if RE_ZH.fullmatch(s):
        return "zh"
    if RE_EN.fullmatch(s):
        return "en"
    return "other"

def name_ok(name: str, name_mode: str) -> bool:
    """
    name_mode 可选：
      - zh_only : 仅纯中文
      - en_only : 仅纯英文
      - zh_or_en: 纯中文 或 纯英文（推荐）
      - mix_ok  : 允许中英混合（弱约束，不推荐）
      - any     : 只要非空都行（不推荐）
    """
    if not name or not name.strip():
        return False

    if name_mode == "any":
        return True

    lang = detect_name_lang(name)

    if name_mode == "zh_only":
        return lang == "zh"
    if name_mode == "en_only":
        return lang == "en"
    if name_mode == "zh_or_en":
        return lang in ("zh", "en")

    if name_mode == "mix_ok":
        s = name.strip()
        has_zh = bool(re.search(r'[\u4e00-\u9fff]', s))
        has_en = bool(re.search(r'[A-Za-z]', s))
        return has_zh or has_en

    raise ValueError(f"Unknown name_mode: {name_mode}")


# ==========================================================
# 2) 身份证 18 位校验（可配置：是否校验校验位）
# ==========================================================
RE_ID18 = re.compile(r'^\d{17}[\dXx]$')
WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
CHECK_MAP = ['customer_segmentation', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']

def id18_ok(id_no: str, verify_checksum: bool) -> bool:
    """
    verify_checksum=True: 校验最后一位校验码
    verify_checksum=False: 只校验格式（18位+最后一位可X）
    """
    if not id_no:
        return False
    s = id_no.strip().upper()
    if not RE_ID18.fullmatch(s):
        return False
    if not verify_checksum:
        return True
    total = sum(int(s[i]) * WEIGHTS[i] for i in range(17))
    return CHECK_MAP[total % 11] == s[-1]


# ==========================================================
# 3) 证件类型过滤（支持多值）
# ==========================================================
def cert_type_ok(cert_type: str, allow_types: Set[str]) -> bool:
    if cert_type is None:
        return False
    return cert_type.strip() in allow_types


# ==========================================================
# 4) 单行校验：返回(是否通过, 失败原因)
# ==========================================================
def validate_row(
    name: str,
    cert_type: str,
    cert_no: str,
    allow_cert_types: Set[str],
    name_mode: str,
    verify_id_checksum: bool,
    require_id18_for_types: Optional[Set[str]],
) -> Tuple[bool, Optional[str]]:

    if not name_ok(name, name_mode=name_mode):
        return False, "name_not_match_mode"

    if not cert_type_ok(cert_type, allow_types=allow_cert_types):
        return False, "certType_not_allowed"

    ct = (cert_type or "").strip()

    # require_id18_for_types:
    #   - None: 对所有允许的证件类型都校验身份证规则
    #   - Set: 只对集合中的证件类型校验身份证规则（比如 {"01"}）
    if require_id18_for_types is None or ct in require_id18_for_types:
        if not id18_ok(cert_no, verify_checksum=verify_id_checksum):
            return False, "certNo_not_valid_18_or_checksum_fail"

    return True, None


# ==========================================================
# 5) 无表头 CSV 过滤：读 raw -> 写 ok/bad
# ==========================================================
def filter_three_cert_no_header_csv(
    in_path: str,
    ok_path: str,
    bad_path: str,
    allow_cert_types: Set[str],
    name_mode: str,
    verify_id_checksum: bool,
    require_id18_for_types: Optional[Set[str]],
    report_every: int = 200000,
) -> None:
    """
    输入无表头，每行格式：name, certType, certNo
    输出：
      - ok.csv  : name,certType,certNo
      - bad.csv : name,certType,certNo,reject_reason
    """

    total = ok = bad = 0

    with open(in_path, "r", encoding="utf-8", newline="") as fin, \
         open(ok_path, "w", encoding="utf-8", newline="") as fok, \
         open(bad_path, "w", encoding="utf-8", newline="") as fbad:

        reader = csv.reader(fin)

        ok_writer = csv.writer(fok)
        bad_writer = csv.writer(fbad)

        # 写出表头（给 JMeter 用更清晰；不想要表头可注释掉这两行）
        ok_writer.writerow(["name", "certType", "certNo"])
        bad_writer.writerow(["name", "certType", "certNo", "reject_reason"])

        for row in reader:
            total += 1

            # 跳过空行
            if not row or all((c is None or str(c).strip() == "") for c in row):
                bad += 1
                bad_writer.writerow(["", "", "", "empty_line"])
                continue

            # 列数不足（少于3列）
            if len(row) < 3:
                bad += 1
                # 尽量把已有列写出去，方便定位原始问题
                name = row[0].strip() if len(row) > 0 and row[0] is not None else ""
                cert_type = row[1].strip() if len(row) > 1 and row[1] is not None else ""
                cert_no = row[2].strip() if len(row) > 2 and row[2] is not None else ""
                bad_writer.writerow([name, cert_type, cert_no, "columns_less_than_3"])
                continue

            # 如果列数 > 3，把多余列拼到 certNo 后面（也可以选择直接忽略）
            # 这里采取“保守策略”：只取前三列，其他列忽略，但记录原因
            name = (row[0] or "").strip()
            cert_type = (row[1] or "").strip()
            cert_no = (row[2] or "").strip()

            # 如果你想把“多余列”也记录到 bad 里，可以改成：extra = row[3:]
            extra_cols_exist = len(row) > 3

            passed, reason = validate_row(
                name=name,
                cert_type=cert_type,
                cert_no=cert_no,
                allow_cert_types=allow_cert_types,
                name_mode=name_mode,
                verify_id_checksum=verify_id_checksum,
                require_id18_for_types=require_id18_for_types,
            )

            if passed and not extra_cols_exist:
                ok += 1
                ok_writer.writerow([name, cert_type, cert_no])
            else:
                bad += 1
                if reason is None and extra_cols_exist:
                    reason = "extra_columns_exist"
                bad_writer.writerow([name, cert_type, cert_no, reason])

            if report_every and total % report_every == 0:
                print(f"[progress] total={total:,} ok={ok:,} bad={bad:,}")

    print(f"[done] total={total:,} ok={ok:,} bad={bad:,}")
    print(f"OK  -> {ok_path}")
    print(f"BAD -> {bad_path}")


# ==========================================================
# 6) main：你只改这里的配置即可
# ==========================================================
def main():
    # =========================
    # ✅ 配置区：你只改这块
    # =========================
    INPUT_CSV = r"D:\PICC_PYTHON_PROJECT\testdata\threeID_1.csv"
    OK_CSV = r"D:\PICC_PYTHON_PROJECT\testdata\threeID_ok.csv"
    BAD_CSV = r"D:\PICC_PYTHON_PROJECT\testdata\threeID_bad.csv"

    # 允许的证件类型（字符串）
    # 例：只过滤01/02 -> {"01","02"}
    #     想过滤01/02/37 -> {"01","02","37"}
    ALLOW_CERT_TYPES = {"01", "02", "37"}

    # 姓名过滤模式：
    # "zh_only" / "en_only" / "zh_or_en" / "mix_ok" / "any"
    NAME_MODE = "zh_or_en"

    # 是否校验身份证校验位（更严格）
    VERIFY_ID_CHECKSUM = True

    # 只对哪些证件类型才强制身份证18位校验：
    # - {"01"} 表示只对01校验（比如01=身份证）
    # - None 表示对所有允许的证件类型都校验
    REQUIRE_ID18_FOR_TYPES = {"01"}
    # REQUIRE_ID18_FOR_TYPES = None

    REPORT_EVERY = 200000  # 进度打印间隔

    # =========================
    # ⛏️ 执行
    # =========================
    filter_three_cert_no_header_csv(
        in_path=INPUT_CSV,
        ok_path=OK_CSV,
        bad_path=BAD_CSV,
        allow_cert_types=ALLOW_CERT_TYPES,
        name_mode=NAME_MODE,
        verify_id_checksum=VERIFY_ID_CHECKSUM,
        require_id18_for_types=REQUIRE_ID18_FOR_TYPES,
        report_every=REPORT_EVERY,
    )


if __name__ == "__main__":
    main()