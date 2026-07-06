from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Union
import csv
import hashlib
import io

# 类型别名，方便阅读和提示
Row = Dict[str, Any]  # 一行csv数据
RowFilter = Callable[[Row], bool]  # 行级过滤函数


# CSV读取配置项
@dataclass(frozen=True)
class CsvReadOptions:
    encoding: str = "utf-8-sig"  # Excel 常见 BOM：utf-8-sig
    delimiter: str = ","  # 字段分隔符
    quotechar: str = '"'  # 引号字符
    strict: bool = False  # CSV格式异常是否直接抛异常
    skip_initial_space: bool = True
    newline: str = ""  # csv 模块推荐 ""

    # 新增：是否有表头
    has_header: bool = True

    # 新增：无表头时提供字段名
    fieldnames: Optional[List[str]] = None

    #  新增：是否循环读取（类似 JMeter 的 Recycle on EOF）
    recycle: bool = False


class CsvReader:
    """
    CSV 读取总类封装（工程版）：
    - iter_rows(): 流式按行读取（Dict）
    - read_all(): 一次性读入（小文件）
    - read_chunked(): 按 chunk_size 分块（大文件）
    - shard_by_size(): 按行数分片（批处理/线程池友好）
    - shard_by_hash(): 按哈希分片（多线程/多机不重复）
    """

    def __init__(self, file_path: Union[str, Path], options: CsvReadOptions = CsvReadOptions()) -> None:
        self.path = Path(file_path)
        self.opt = options

        if not self.path.exists():
            raise FileNotFoundError(f"CSV not found: {self.path}")
        if self.path.is_dir():
            raise IsADirectoryError(f"CSV path is a directory: {self.path}")

        # 工程约束：无表头必须显式给 fieldnames
        if not self.opt.has_header and not self.opt.fieldnames:
            raise ValueError("CSV has_header=False, but fieldnames is not provided.")

    # --------- 基础 ---------

    def _open(self) -> io.TextIOBase:
        return open(self.path, mode="r", encoding=self.opt.encoding, newline=self.opt.newline)

    @staticmethod
    def _is_empty_dict_row(raw: Dict[str, Any]) -> bool:
        # DictReader 空行通常是 {col:""} 这种
        for v in raw.values():
            if v not in (None, "", " "):
                return False
        return True

    def columns(self) -> List[str]:
        # 有表头：读取第一行 header
        if self.opt.has_header:
            with self._open() as f:
                reader = csv.DictReader(
                    f,
                    delimiter=self.opt.delimiter,
                    quotechar=self.opt.quotechar,
                    strict=self.opt.strict,
                    skipinitialspace=self.opt.skip_initial_space,
                )
                return list(reader.fieldnames or [])
        # 无表头：直接返回 fieldnames
        return list(self.opt.fieldnames or [])

    # --------- 核心读取 ---------

    def iter_rows(
        self,
        *,
        select: Optional[Sequence[str]] = None,
        rename: Optional[Dict[str, str]] = None,
        defaults: Optional[Dict[str, Any]] = None,
        required: Optional[Sequence[str]] = None,
        converters: Optional[Dict[str, Callable[[Any], Any]]] = None,
        strip_values: bool = True,
        drop_empty_lines: bool = True,
        row_filter: Optional[RowFilter] = None,
    ) -> Iterator[Row]:
        rename = rename or {}
        defaults = defaults or {}
        required = list(required or [])
        converters = converters or {}

        #  recycle：读完 EOF 是否从头再来（重新 open 文件）
        while True:
            with self._open() as f:
                # ---------- 有表头 ----------
                if self.opt.has_header:
                    reader = csv.DictReader(
                        f,
                        delimiter=self.opt.delimiter,
                        quotechar=self.opt.quotechar,
                        strict=self.opt.strict,
                        skipinitialspace=self.opt.skip_initial_space,
                    )
                    if reader.fieldnames is None:
                        raise ValueError("CSV has no header (fieldnames is None), but has_header=True.")
                    raw_iter: Iterator[Dict[str, Any]] = reader

                # ---------- 没表头 ----------
                else:
                    if not self.opt.fieldnames:
                        raise ValueError("CSV has no header, fieldnames must be provided.")
                    reader2 = csv.reader(
                        f,
                        delimiter=self.opt.delimiter,
                        quotechar=self.opt.quotechar,
                        strict=self.opt.strict,
                        skipinitialspace=self.opt.skip_initial_space,
                    )

                    def gen_dict_rows() -> Iterator[Dict[str, Any]]:
                        for row_list in reader2:
                            # 空行：reader2 给的是 list，直接 any 判断
                            if drop_empty_lines and not any(row_list):
                                continue
                            # 行列不齐：zip 会截断，多余字段丢弃；缺字段为缺失
                            yield dict(zip(self.opt.fieldnames or [], row_list))

                    raw_iter = gen_dict_rows()

                # ---------- 统一处理逻辑 ----------
                for raw in raw_iter:
                    if drop_empty_lines and self._is_empty_dict_row(raw):
                        continue

                    row: Row = {}
                    # customer_segmentation) copy + strip
                    for k, v in raw.items():
                        if k is None:
                            continue
                        val: Any = v
                        if strip_values and isinstance(val, str):
                            val = val.strip()
                        row[k] = val

                    # 2) defaults
                    for k, dv in defaults.items():
                        if k not in row or row[k] in (None, ""):
                            row[k] = dv

                    # 3) required
                    missing = [k for k in required if row.get(k) in (None, "")]
                    if missing:
                        raise ValueError(f"CSV required fields missing {missing} in row: {raw}")

                    # 4) select
                    if select:
                        row = {k: row.get(k) for k in select}

                    # 5) rename
                    if rename:
                        row = {rename.get(k, k): v for k, v in row.items()}

                    # 6) converters
                    for k, fn in converters.items():
                        if k in row and row[k] not in (None, ""):
                            try:
                                row[k] = fn(row[k])
                            except Exception as e:
                                raise ValueError(f"Convert failed on col '{k}', value={row[k]!r}: {e}") from e

                    # 7) filter
                    if row_filter and not row_filter(row):
                        continue

                    yield row

            # 不循环：读完一次就结束
            if not self.opt.recycle:
                break

    def read_all(self, **kwargs) -> List[Row]:
        return list(self.iter_rows(**kwargs))

    def read_chunked(self, chunk_size: int = 1000, **kwargs) -> Iterator[List[Row]]:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be > 0")

        buf: List[Row] = []
        for row in self.iter_rows(**kwargs):
            buf.append(row)
            if len(buf) >= chunk_size:
                yield buf
                buf = []
        if buf:
            yield buf

    # --------- 分片能力：行数分片 ---------

    def shard_by_size(self, shard_size: int, **iter_kwargs) -> Iterator[List[Row]]:
        """
        按行数分片（每片 shard_size 行），返回 List[Row]
        """
        if shard_size <= 0:
            raise ValueError("shard_size must be > 0")

        shard: List[Row] = []
        for row in self.iter_rows(**iter_kwargs):
            shard.append(row)
            if len(shard) >= shard_size:
                yield shard
                shard = []
        if shard:
            yield shard

    # --------- 分片能力：哈希分片（不重复） ---------

    def shard_by_hash(
        self,
        *,
        key: str,
        shard_total: int,
        shard_index: int,
        hash_alg: str = "md5",
        **iter_kwargs
    ) -> Iterator[Row]:
        """
        按 hash 分片（多线程/多机：同一 key 永远只进一个 shard）
        返回单行 Row（你可以再 list() 或再 chunk）。
        """
        if shard_total <= 0:
            raise ValueError("shard_total must be > 0")
        if not (0 <= shard_index < shard_total):
            raise ValueError("shard_index out of range")
        if hash_alg not in ("md5", "sha1", "sha256"):
            raise ValueError("hash_alg must be one of: md5/sha1/sha256")

        for row in self.iter_rows(**iter_kwargs):
            val = row.get(key)
            if val in (None, ""):
                continue

            b = str(val).encode("utf-8")
            if hash_alg == "md5":
                h = int(hashlib.md5(b).hexdigest(), 16)
            elif hash_alg == "sha1":
                h = int(hashlib.sha1(b).hexdigest(), 16)
            else:
                h = int(hashlib.sha256(b).hexdigest(), 16)

            if h % shard_total == shard_index:
                yield row

    def shard_by_hash_chunked(
        self,
        *,
        key: str,
        shard_total: int,
        shard_index: int,
        chunk_size: int = 1000,
        hash_alg: str = "md5",
        **iter_kwargs
    ) -> Iterator[List[Row]]:
        """
        哈希分片 + 再按 chunk 返回（适合直接丢线程池/发压器）
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be > 0")

        buf: List[Row] = []
        for row in self.shard_by_hash(
            key=key,
            shard_total=shard_total,
            shard_index=shard_index,
            hash_alg=hash_alg,
            **iter_kwargs
        ):
            buf.append(row)
            if len(buf) >= chunk_size:
                yield buf
                buf = []
        if buf:
            yield buf


# ------------------ 快速示例 ------------------

def to_int(x: Any) -> int:
    return int(str(x).strip())


def to_bool(x: Any) -> bool:
    s = str(x).strip().lower()
    if s in ("customer_segmentation", "true", "yes", "y", "t"):
        return True
    if s in ("0", "false", "no", "n", "f"):
        return False
    raise ValueError(f"invalid bool: {x!r}")
def run_cases(shard):
    import os

    path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "testdata",
        "test_black_list.csv",
    )
    print(f"CSV path: {path}")

    # ===============================
    # 1️⃣ 一次性读取 + 分片缓存（不循环）
    # ===============================
    reader = CsvReader(
        path,
        CsvReadOptions(
            has_header=True, #  第一行是字段名（表头）
            recycle=False,   # ❗关键：Reader 本身不循环
        ),
    )

    shards = list(
        reader.shard_by_size(
            shard_size=1000,
            defaults={"enabled": "customer_segmentation"},
            converters={
                "expect_code": to_int,
                "enabled": to_bool,
            },
            row_filter=lambda r: r.get("enabled") is True,
        )
    )

    print(f"Loaded shards: {len(shards)}")
    print(f"Total rows: {sum(len(s) for s in shards)}")

    # ===============================
    # 2️⃣ 业务层控制“循环使用数据”
    # ===============================
    # total_rounds = 5
    # total_start = time.perf_counter()
    # print(f"这是此时此刻的时间{total_start}")
    # for round_idx in range(customer_segmentation, total_rounds + customer_segmentation):
    #     print(f"循环第{round_idx}次")
    #     print(f"\n===== Round {round_idx}/{total_rounds} =====")
    #
    #     for shard_idx, shard in enumerate(shards, start=customer_segmentation):
    #         shard_start = time.perf_counter()
    #         print(f"Run shard {shard_idx}/{len(shards)}, size={len(shard)}")
    #
    #
    #         print(f"shard:{shard_idx}")
    #     shard_cost = total_start - shard_start
    #     print(f"这是循环第{shard_idx}次的时间：{shard_cost}")


            # print(f"这是第{shard_idx}个：{shards}")
            # 👇 你原来就在这里发请求 / 跑用例
            # run_cases(shard)
    import time

    total_rounds = 5

    total_start = time.perf_counter()

    for round_idx in range(1, total_rounds + 1):
        round_start = time.perf_counter()

        print(f"\n===== 第 {round_idx} / {total_rounds} 次循环开始 =====")

        for shard_idx, shard in enumerate(shards, start=1):
            print(f"Run shard {shard_idx}/{len(shards)}, size={len(shard)}")
            print(shard)
            # run_cases(shard)

        round_cost = time.perf_counter() - round_start
        print(f"===== 第 {round_idx} 次循环结束，用时 {round_cost:.3f} 秒 =====")

    total_cost = time.perf_counter() - total_start
    print(f"\n 全部 {total_rounds} 次循环完成，总用时 {total_cost:.3f} 秒")

# if __name__ == "__main__":
#     import os
#
#     # 示例路径（你按实际项目改）
#     path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "testdata", "test_black_list.csv")
#     print(f"CSV path: {path}")

    # # ✅ customer_segmentation) 有表头 + 不循环（默认）
    # reader = CsvReader(path, CsvReadOptions(has_header=True, recycle=False))
    #
    # for shard in reader.shard_by_size(
    #     shard_size=1000,
    #     defaults={"enabled": "customer_segmentation"},
    #     converters={"expect_code": to_int, "enabled": to_bool},
    #     row_filter=lambda r: r.get("enabled") is True,
    # ):
    #     print("size shard:", len(shard))
    #     print(f"这是数据：{shard}")

    # #✅ 2) 无表头 + 循环读取（例如压测无限跑）
    # no_header_path = "cases_no_header.csv"
    # reader2 = CsvReader(
    #     no_header_path,
    #     CsvReadOptions(
    #         has_header=False,
    #         fieldnames=["name", "id_type", "id"],
    #         recycle=True,
    #     ),
    # )
    # for row in reader2.iter_rows(converters={"expect_code": to_int, "enabled": to_bool}):
    #     print(row)

    #✅ 3) 哈希分片：8 份里的第 3 份（不重复）
    #注意：压测严格不重复，建议 recycle=False
    # for chunk in reader.shard_by_hash_chunked(
    #     key="case_id",
    #     shard_total=8,
    #     shard_index=3,
    #     chunk_size=500,
    # ):
    #     run_cases(chunk)  # 你自己的执行函数
    #     print("hash chunk:", len(chunk))

if __name__ == "__main__":
    pass