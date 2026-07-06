import pandas as pd
import os

class ReadData:
    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        self.path_name = os.path.join(base_dir, "testdata", "data-画像.xls")  # 支持 .xls 和 .xlsx
        print(f"📖 当前用例路径：{self.path_name}")

        # 自动选引擎（xls 用 xlrd，xlsx 用 openpyxl）
        if self.path_name.endswith(".xlsx"):
            self.df = pd.read_excel(self.path_name, engine="openpyxl")
        else:
            self.df = pd.read_excel(self.path_name, engine="xlrd")
        # 去除两边空格
        self.df.columns = self.df.columns.str.strip()  # 去字段名的空格
        # 替代 applymap：逐列 map，而不是整表 applymap
        self.df = self.df.apply(lambda col: col.map(lambda x: str(x).strip()) if col.dtype == 'object' else col)

        # 删除空行
        self.df.dropna(how="all", inplace=True)

        # 特殊处理 name 字段
        if "name" in self.df.columns:
            self.df["name"] = self.df["name"].str.lower().str.strip()
    def read_excel(self):
        return self.df.to_dict(orient="records")  # 转成 list[dict]


if __name__ == '__main__':
    reader = ReadData()
    cases = reader.read_excel()
    print(cases)

