
from pathlib import Path
# #
# # testcase_dir = Path(__file__).resolve().parent
# testcase_dir1 = Path(__file__)
# testcase_dir2 = Path(__file__).resolve()
#
# # print(f"这是{testcase_dir}")
# print(f"这是{testcase_dir1}")
# print(f"这是{testcase_dir2}")
# # ranges = collect_ranges_from_dir(testcase_dir)


testcase_dir = Path(__file__).resolve().parent

print(f"这是什么目录{testcase_dir}")

ranges: set[tuple[int, int]] = set()
print(ranges)


