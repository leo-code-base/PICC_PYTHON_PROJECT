import GBaseConnector
from automation.app.data_engine.read_config import ReadConfig
from automation.app.core import acrm_crypto_util
import re
iv,key = acrm_crypto_util.generate_iv("dev")
class GBbaseClient(Exception):
    def __init__(self):
        self.host = acrm_crypto_util.decrypt_value(ReadConfig().get_config("GBase","host"),iv,key)
        self.port = ReadConfig().get_config("GBase","port")
        self.user = ReadConfig().get_config("GBase", "user")
        # self.pwd = ReadConfig().get_config("GBase", "pwd")
        self.pwd = acrm_crypto_util.decrypt_value(ReadConfig().get_config("GBase", "pwd"),iv,key)
        self.database = ReadConfig().get_config("GBase", "database")
        self.conn = GBaseConnector.connect(
            host = self.host,
            port = int(self.port),
            user = self.user,
            password = self.pwd,
            database = self.database  # 改成你实际数据库名
        )
        self.cursor = self.conn.cursor()
        self.sql_limit = ReadConfig().get_config("db","sql_limit")

    def query(self, sql):
        """
        执行查询：
        - 把本次结果集一次性 fetch 完，避免 Unread result 问题
        - 只返回第一行，转成 dict，所有 value 转成字符串
        - 如果没有结果，返回 {}
        """
        # 执行 SQL

        self.cursor.execute(sql)
        # 一次性把结果集全部读出来，避免留下未读结果
        rows = self.cursor.fetchall()
        if not rows:
            # 没有任何记录
            return {}
        # 只取第一行（保持你原来的返回结构：单个 dict）
        row = rows[0]
        # 拿字段名
        columns = [col[0] for col in self.cursor.description]
        # 组装成 dict
        result = dict(zip(columns, row))
        # 统一把 value 转成字符串（None 也处理一下）
        for k, v in result.items():
            if v is None:
                result[k] = ""
            else:
                result[k] = str(v)
        return result
        # finally:
        #     self.cursor.close()
    def query_all(self, sql,key = None):
        print(f"这是sql查看{sql}")
        print()
        sql = re.sub(r"\$\{SIZE\}", self.sql_limit,sql)
        print(f"这是sql查看替换后{sql}")
        if sql == "sql":
            print(f"这是sql{sql}")
            return []
        self.cursor.execute(sql)
        # row = self.cursor.fetchone()
        rows = self.cursor.fetchall()
        print(f"这是：{rows}")
        if rows == []:
            return []

        if rows is None:
            # print(f"这是查询结果==============={rows}")
            return {}
        else:
            # print(f"这是查询结果==============={rows}")

            columns = [col[0] for col in self.cursor.description]
            result = [dict(zip(columns,row)) for row in rows]
            print(f"这是结果{result}")
                # if res_type = "customer_segmentation":
            res_dic = {}
            res_dic[key] = result[0]

            # print(f"这是1111{res_dic}")
            # print(f"数据类型{result}")
            #如果需要返回列表 key 是None
            if key == None:
                return result
            # 如果需要返回字典 key 是 非None
            elif key == "[]":
                rows = [x[0] for x in rows]
                # print(f"这是123{rows}")
                return rows
            else:
                return res_dic


    # def query_limit(self, sql,h):
    #     print(sql)
    #     print(h)
    #     self.cursor.execute(sql,h)
    #     # row = self.cursor.fetchone()
    #     rows = self.cursor.fetchall()
    #     if rows is None:
    #         print(f"这是查询结果==============={rows}")
    #         return {}
    #     else:
    #         print(f"这是查询结果==============={rows}")
    #
    #         columns = [col[0] for col in self.cursor.description]
    #         result = [dict(zip(columns,row)) for row in rows]
    #         # print(result)
    #
    #         return result

    def query_limit(self, sql, h=None):
        """
        sql: 含有占位符的 SQL 或纯 SQL
        h: tuple 或 list，占位符参数；如果没有占位符可以传 None
        """
        print("SQL====>", sql)
        print("Params====>", h)

        # 判断是否需要带参数执行
        if h is not None:
            self.cursor.execute(sql, h)
        else:
            self.cursor.execute(sql)

        rows = self.cursor.fetchall()

        if not rows:  # rows == [] 时也能判断为空
            print("查询结果为空 []")
            return []

        # 获取字段名称
        columns = [col[0] for col in self.cursor.description]

        # 组装每一行 => 转成 dict
        result = [dict(zip(columns, row)) for row in rows]

        print("组装后的结果 =>", result)
        return result
    def query_rely(self):
        pass
#=======================================




#=====================================

    def execute(self, sql):
        self.cursor.execute(sql)
        self.conn.commit()

    def close(self):
        self.cursor.close()
        self.conn.close()

    def query_test(self, sql):
        # print(f"查看格式{sql}")
        self.cursor.execute(sql)
        row = self.cursor.fetchone()
        # row = self.cursor.fetchall()
        if row is None:
            # print(f"这是查询结果==============={row}")
            return {}
        else:
            # print(f"这是查询结果==============={row}")
            columns = [col[0] for col in self.cursor.description]
            result = dict(zip(columns, row))
            for k, v in result.items():
                if v != str:
                    # print("这不是")
                    result[k] = str(v)
            return result






if __name__ == '__main__':
    gbase = GBbaseClient()
    eee = """select
 t.custId,
 t.comCode,
 t.provinceCode
from
 (
  select
   dy.CUSTOMER_CODE as custId,
   min( ps.prov_comcode ) as comCode,
   min( ps.prov_comcode ) as provinceCode
  from
   (
    select
     CUSTOMER_CODE
    from
     crmdm.dm_p_custportrait_custply
    where
     OP_TYPE <> 'D'
    group by
     CUSTOMER_CODE limit ${SIZE}
   ) dy join crmdm.dm_p_custportrait_plyhis ps on
   ps.CUSTOMER_CODE = dy.CUSTOMER_CODE
  group by
   dy.CUSTOMER_CODE
 ) t limit ${SIZE}"""
    sql = gbase.query_all(eee)
    print(f"这是{sql}")


