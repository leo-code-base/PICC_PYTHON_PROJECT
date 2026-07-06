"""
统计 Python 项目代码行数
- 统计 .py 文件
- 可排除 venv / test / cache
- 区分：总行数 / 空行 / 注释 / 有效代码
"""

from pathlib import Path

EXCLUDE_DIRS = {
    ".venv", "venv", "__pycache__", "test", ".git"
}


def should_skip(path: Path) -> bool:
    return any(part in EXCLUDE_DIRS for part in path.parts)


def count_python_lines(root: str = ".") -> dict:
    stats = {
        "files": 0,
        "total": 0,
        "blank": 0,
        "comment": 0,
        "code" : 0
    }

    for py in Path(root).rglob("*.py"):
        if should_skip(py):
            continue

        stats["files"] += 1

        with py.open(encoding="utf-8", errors="ignore") as f:
            for line in f:
                stats["total"] += 1
                stripped = line.strip()

                if not stripped:
                    stats["blank"] += 1
                elif stripped.startswith("#"):
                    stats["comment"] += 1
                else:
                    stats["code"] += 1

    return stats


if __name__ == "__main__":

    result = count_python_lines()
    print("\n📊 Python 代码统计结果")
    print("-" * 30)
    print(f"📁 文件数     : {result['files']}")
    print(f"📄 总行数     : {result['total']}")
    print(f"⬜ 空行       : {result['blank']}")
    print(f"💬 注释行     : {result['comment']}")
    print(f"🔥 有效代码行 : {result['code']}")