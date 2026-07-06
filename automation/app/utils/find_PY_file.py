# -*- coding: utf-8 -*-
"""
@File    : find_PY_file.py
@Author  : XuMeng
@Created : 2026/3/3 10:22
@Desc    :

"""
import ast
from pathlib import Path
from collections import defaultdict


# =========================
# 工具函数
# =========================

def norm_mod(s: str) -> str:
    return s.replace("\\", ".").replace("/", ".").rstrip(".py")


def file_to_module(root: Path, file: Path) -> str:
    rel = file.relative_to(root).with_suffix("")
    return ".".join(rel.parts)


def scan_imports(py_file: Path):
    try:
        text = py_file.read_text(encoding="utf-8")
        tree = ast.parse(text, filename=str(py_file))
    except Exception:
        return []

    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                imports.append(("import", a.name))
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            imports.append(("from", mod))
    return imports


# =========================
# 核心方法：查找谁引用了 target_module
# =========================

def find_callers(project_root: Path, target: str):
    root = project_root.resolve()
    target_mod = norm_mod(target)

    # 如果传的是文件路径
    if target.endswith(".py") or "/" in target or "\\" in target:
        target_path = (root / target).resolve()
        if target_path.exists():
            target_mod = file_to_module(root, target_path)

    callers = defaultdict(list)

    for f in root.rglob("*.py"):
        mod = file_to_module(root, f)

        for kind, m in scan_imports(f):

            if m == target_mod:
                callers[target_mod].append(str(f))

            elif m.startswith(target_mod + "."):
                callers[target_mod].append(str(f))

            if kind == "import" and target_mod.startswith(m + "."):
                callers[target_mod].append(str(f))

    return sorted(set(callers[target_mod]))


# =========================
# main
# =========================

def main():
    project_root = Path(".")
    target_module = "app/core/data_engine/read_data.py"  #  你只改这里

    result = find_callers(project_root, target_module)

    print(f"\n目标模块: {target_module}\n")

    if result:
        print("被以下文件引用：\n")
        for r in result:
            print(" -", r)
    else:
        print("没有找到静态引用（可能是动态导入或 pytest 机制）")


if __name__ == "__main__":
    main()
