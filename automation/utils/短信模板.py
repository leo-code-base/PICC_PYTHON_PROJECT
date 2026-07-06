import csv

data = {
    "policyNo": "11111111",
    "cmName": "张三",
    "cmJobNo": "333",
    "yearMonth": "2001/customer_segmentation",
    "date": 26
}

file_path = "data.csv"

with open(file_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=data.keys())

    writer.writeheader()  # 写表头
    writer.writerow(data)  # 写一行数据