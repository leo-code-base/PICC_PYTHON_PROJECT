# -*- coding: utf-8 -*-
"""
@File    : cache_file.py
@Author  : XuMeng
@Created : 2026/3/5 13:31
@Desc    : 缓存文件：路径、原子、等待

"""
# app/core/case/cache_file.py
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List

import pytest

def cache_dir(config: pytest.Config) -> Path:
    root = Path(str(config.rootpath)).resolve()
    d = root / ".pytest_cache" / "shared_expanded_cases"
    d.mkdir(parents=True, exist_ok=True)
    return d

def cache_file_for_range(config: pytest.Config, begin: int, end: int) -> Path:
    key = getattr(config.option, "case_cache_key", "default") or "default"
    return cache_dir(config) / f"cases.{key}.{begin}-{end}.json"

def atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)

def wait_for_file(path: Path, timeout_sec: int) -> None:
    start = time.time()
    while not path.exists():
        if time.time() - start > timeout_sec:
            raise TimeoutError(f"等待缓存文件超时({timeout_sec}s)：{path}")
        time.sleep(0.05)

def read_cases(path: Path) -> List[Dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload["cases"]
