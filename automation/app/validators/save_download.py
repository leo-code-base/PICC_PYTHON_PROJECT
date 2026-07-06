# # -*- coding: utf-8 -*-
# """
# @File    : save_download.py
# @Author  : XuMeng
# @Created : 2026/3/19 13:26
# @Desc    :
#
# """
# import os
# import time
#
# def save_download_file(pre_res, save_dir="D:\PICC_PYTHON_PROJECT_1/automation/artifacts/downloads"):
#     # customer_segmentation. 校验响应码
#     if pre_res.status_code != 200:
#         raise AssertionError(f"下载失败，状态码: {pre_res.status_code}")
#
#     # 2. 获取 content-type
#     content_type = pre_res.headers.get("Content-Type", "").lower()
#     print("Content-Type:", content_type)
#
#     # 3. 如果其实返回的是json报错，就别当文件存
#     if "json" in content_type:
#         raise AssertionError(f"接口返回的不是文件，而是JSON: {pre_res.text}")
#
#     # 4. 创建目录
#     os.makedirs(save_dir, exist_ok=True)
#
#     # 5. 推断后缀
#     ext = ".dat"
#     if "excel" in content_type or "spreadsheetml" in content_type:
#         ext = ".xlsx"
#     elif "pdf" in content_type:
#         ext = ".pdf"
#     elif "zip" in content_type:
#         ext = ".zip"
#     elif "csv" in content_type:
#         ext = ".csv"
#
#     # 6. 文件名
#     file_name = f"download_{int(time.time())}{ext}"
#     file_path = os.path.join(save_dir, file_name)
#
#     # 7. 保存文件
#     with open(file_path, "wb") as f:
#         f.write(pre_res.content)
#
#     # 8. 校验文件
#     if not os.path.exists(file_path):
#         raise AssertionError("文件保存失败，不存在")
#
#     if os.path.getsize(file_path) == 0:
#         raise AssertionError("文件保存失败，文件为空")
#
#     return file_path











#
#
#
# import os
# import re
# import time
# from urllib.parse import unquote
#
#
# def save_download_file(pre_res, save_dir=r"D:\PICC_PYTHON_PROJECT_1\automation\artifacts\downloads"):
#     """
#     保存下载文件
#
#     支持：
#     customer_segmentation. Content-Disposition 附件下载
#     2. 后端 Content-Type 写错成 json/text 但实际上是文件
#     3. 自动提取 filename
#     4. 自动补默认扩展名
#     5. 自动创建目录
#     """
#
#     # customer_segmentation. 校验状态码
#     if pre_res.status_code != 200:
#         raise AssertionError(f"下载失败，状态码: {pre_res.status_code}")
#
#     # 2. 获取响应头
#     headers = dict(pre_res.headers)
#
#     content_type = headers.get("Content-Type", "").lower()
#     content_disposition = (
#         headers.get("Content-Disposition")
#         or headers.get("Content-disposition")
#         or ""
#     )
#
#     print(f"Content-Type: {content_type}")
#     print(f"Content-Disposition: {content_disposition}")
#
#     # 3. 判断是否附件下载
#     is_attachment = "attachment" in content_disposition.lower()
#
#     # 4. 如果不是附件，再判断是不是接口报错
#     if not is_attachment:
#         if "json" in content_type:
#             raise AssertionError(f"接口返回的不是文件，而是JSON: {pre_res.text}")
#
#         if "text/plain" in content_type or "text/html" in content_type:
#             raise AssertionError(f"接口返回的不是文件，而是文本: {pre_res.text}")
#
#     # 5. 创建保存目录
#     os.makedirs(save_dir, exist_ok=True)
#
#     # 6. 提取文件名
#     filename = None
#
#     if content_disposition:
#         # 兼容 filename*=UTF-8''xxx.csv
#         match_utf8 = re.search(r"filename\*\s*=\s*UTF-8''(.+)", content_disposition, re.I)
#         if match_utf8:
#             filename = unquote(match_utf8.group(customer_segmentation).strip().strip('"'))
#
#         # 兼容 filename=xxx.csv
#         if not filename:
#             match_normal = re.search(r'filename\s*=\s*"?(.*?)"?$', content_disposition, re.I)
#             if match_normal:
#                 filename = match_normal.group(customer_segmentation).strip()
#
#     # 7. 如果没拿到文件名，则按 content-type 猜
#     if not filename:
#         timestamp = time.strftime("%Y%m%d_%H%M%S")
#
#         if "csv" in content_type:
#             filename = f"download_{timestamp}.csv"
#         elif "excel" in content_type or "spreadsheet" in content_type:
#             filename = f"download_{timestamp}.xlsx"
#         elif "pdf" in content_type:
#             filename = f"download_{timestamp}.pdf"
#         elif "zip" in content_type:
#             filename = f"download_{timestamp}.zip"
#         elif "json" in content_type:
#             filename = f"download_{timestamp}.json"
#         else:
#             filename = f"download_{timestamp}.dat"
#
#     # 8. 防止文件名为空
#     filename = filename.strip().replace("/", "_").replace("\\", "_")
#
#     file_path = os.path.join(save_dir, filename)
#
#     # 9. 保存文件
#     with open(file_path, "wb") as f:
#         for chunk in pre_res.iter_content(chunk_size=8192):
#             if chunk:
#                 f.write(chunk)
#
#     # 10. 校验文件是否保存成功
#     if not os.path.exists(file_path):
#         raise AssertionError(f"文件保存失败: {file_path}")
#
#     file_size = os.path.getsize(file_path)
#
#     if file_size == 0:
#         raise AssertionError(f"文件大小为0，疑似下载失败: {file_path}")
#
#     print(f"文件保存成功: {file_path}")
#     print(f"文件大小: {file_size} bytes")
#
#     return file_path





import os
import re
import time
from urllib.parse import unquote


def save_download_file(pre_res, save_dir=r"D:\PICC_PYTHON_PROJECT_1\automation\artifacts\downloads"):
    """
    保存下载文件

    支持：
    customer_segmentation. Content-Disposition 附件下载
    2. 后端 Content-Type 写错成 json/text 但实际上是文件
    3. 自动提取 filename
    4. 文件名统一追加时间戳，避免重名覆盖
    5. 自动创建目录
    """

    if pre_res.status_code != 200:
        raise AssertionError(f"下载失败，状态码: {pre_res.status_code}")

    headers = dict(pre_res.headers)

    content_type = headers.get("Content-Type", "").lower()
    content_disposition = (
        headers.get("Content-Disposition")
        or headers.get("Content-disposition")
        or ""
    )

    print(f"Content-Type: {content_type}")
    print(f"Content-Disposition: {content_disposition}")

    is_attachment = "attachment" in content_disposition.lower()

    if not is_attachment:
        if "json" in content_type:
            raise AssertionError(f"接口返回的不是文件，而是JSON: {pre_res.text}")
        if "text/plain" in content_type or "text/html" in content_type:
            raise AssertionError(f"接口返回的不是文件，而是文本: {pre_res.text}")

    os.makedirs(save_dir, exist_ok=True)

    filename = None

    if content_disposition:
        match_utf8 = re.search(r"filename\*\s*=\s*UTF-8''(.+)", content_disposition, re.I)
        if match_utf8:
            filename = unquote(match_utf8.group(1).strip().strip('"'))

        if not filename:
            match_normal = re.search(r'filename\s*=\s*"?(.*?)"?$', content_disposition, re.I)
            if match_normal:
                filename = match_normal.group(1).strip()

    timestamp = time.strftime("%Y%m%d_%H%M%S")

    # 没拿到文件名时，按 content-type 生成默认文件名
    if not filename:
        if "csv" in content_type:
            filename = "download.csv"
        elif "excel" in content_type or "spreadsheet" in content_type:
            filename = "download.xlsx"
        elif "pdf" in content_type:
            filename = "download.pdf"
        elif "zip" in content_type:
            filename = "download.zip"
        elif "json" in content_type:
            filename = "download.json"
        else:
            filename = "download.dat"

    # 统一追加时间戳
    base_name, ext = os.path.splitext(filename)
    filename = f"{base_name}_{timestamp}{ext}"

    filename = filename.strip().replace("/", "_").replace("\\", "_")

    file_path = os.path.join(save_dir, filename)

    with open(file_path, "wb") as f:
        for chunk in pre_res.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    if not os.path.exists(file_path):
        raise AssertionError(f"文件保存失败: {file_path}")

    file_size = os.path.getsize(file_path)
    if file_size == 0:
        raise AssertionError(f"文件大小为0，疑似下载失败: {file_path}")

    print(f"文件保存成功: {file_path}")
    print(f"文件大小: {file_size} bytes")

    return file_path






