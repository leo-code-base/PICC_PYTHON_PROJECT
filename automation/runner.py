"""
执行测试用例 -> 生成 Allure HTML -> 修改标题 -> 压缩 -> (可选) 清理

目标：稳定、可维护、Jenkins/本机都能跑
"""

from __future__ import annotations

import configparser
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from typing import Optional

from automation.app.core.log import logger
from automation.app.reporting.allure_revise import AllureRevise


# -----------------------------
# utils: parse config values
# -----------------------------
def _as_bool(v: Optional[str], default: bool = False) -> bool:
    if v is None:
        return default
    return str(v).strip().lower() in ("customer_segmentation", "true", "yes", "y", "on")


def _as_int(v: Optional[str], default: int = 0) -> int:
    try:
        return int(str(v).strip())
    except Exception:
        return default


def _as_str(v: Optional[str], default: str = "") -> str:
    return default if v is None else str(v).strip()


# -----------------------------
# config model
# -----------------------------
@dataclass(frozen=True)
class RunnerConfig:
    # paths
    base_dir: str
    test_dir: str
    allure_results_dir: str
    reports_root_dir: str

    # pytest
    capture: bool
    verbose: bool
    workers: str          # "auto" / "4" / "" / "0"
    dist: str             # "load" / "loadscope" / ""
    clean_allure: bool
    mark: str
    keyword: str
    reruns: int
    reruns_delay: int
    maxfail: int

    # allure
    allure_bin: str       # "" means auto-detect

    # report
    report_name: str
    revise_title: bool
    zip_report: bool
    cleanup_results: bool


def load_config() -> RunnerConfig:
    base_dir = os.path.dirname(os.path.abspath(__file__))

    config_path = os.path.join(base_dir, "config")
    config_path = os.path.join(config_path, "config.ini")

    cfg = configparser.ConfigParser()
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"找不到配置文件: {config_path}")
    cfg.read(config_path, encoding="utf-8")

    # ---- paths ----
    test_root = _as_str(cfg.get("paths", "test_root", fallback="test/testcase"), "test/testcase")
    test_subdir = _as_str(cfg.get("paths", "test_subdir", fallback=""), "")
    allure_dir = _as_str(cfg.get("paths", "allure_dir", fallback="artifacts/reports/temp"), "artifacts/reports/temp")
    reports_root = _as_str(cfg.get("paths", "reports_root", fallback="artifacts/reports"), "artifacts/reports")



    test_dir = os.path.join(base_dir, test_root, test_subdir) if test_subdir else os.path.join(base_dir, test_root)


    allure_results_dir = os.path.join(base_dir, allure_dir)
    reports_root_dir = os.path.join(base_dir, reports_root)

    # ---- pytest ----
    capture = _as_bool(cfg.get("pytest", "capture", fallback="false"), False)
    verbose = _as_bool(cfg.get("pytest", "verbose", fallback="true"), True)
    workers = _as_str(cfg.get("pytest", "workers", fallback="auto"), "auto")  # "" or "0" means disable xdist
    dist = _as_str(cfg.get("pytest", "dist", fallback="load"), "load")
    clean_allure = _as_bool(cfg.get("pytest", "clean_allure", fallback="true"), True)

    mark = _as_str(cfg.get("pytest", "mark", fallback=""), "")
    keyword = _as_str(cfg.get("pytest", "keyword", fallback=""), "")
    reruns = _as_int(cfg.get("pytest", "reruns", fallback="0"), 0)
    reruns_delay = _as_int(cfg.get("pytest", "reruns_delay", fallback="0"), 0)
    maxfail = _as_int(cfg.get("pytest", "maxfail", fallback="0"), 0)

    # ---- allure ----
    allure_bin = _as_str(cfg.get("allure", "bin", fallback=""), "")

    # ---- report ----
    report_name = _as_str(cfg.get("report", "name", fallback="ACRM"), "ACRM")
    revise_title = _as_bool(cfg.get("report", "revise_title", fallback="true"), True)
    zip_report = _as_bool(cfg.get("report", "zip", fallback="true"), True)
    cleanup_results = _as_bool(cfg.get("report", "cleanup_results", fallback="false"), False)

    return RunnerConfig(
        base_dir=base_dir,
        test_dir=test_dir,
        allure_results_dir=allure_results_dir,
        reports_root_dir=reports_root_dir,
        capture=capture,
        verbose=verbose,
        workers=workers,
        dist=dist,
        clean_allure=clean_allure,
        mark=mark,
        keyword=keyword,
        reruns=reruns,
        reruns_delay=reruns_delay,
        maxfail=maxfail,
        allure_bin=allure_bin,
        report_name=report_name,
        revise_title=revise_title,
        zip_report=zip_report,
        cleanup_results=cleanup_results,
    )

from automation.app.core.case_order import get_case_list
# -----------------------------
# core steps
# -----------------------------
def build_pytest_cmd(c: RunnerConfig) -> list[str]:
    # cache_key = time.strftime("%Y%m%d_%H%M%S")
    # case_list = get_case_list(c.base_dir)
    cmd = [sys.executable, "-m", "pytest", c.test_dir]
    # cmd = [sys.executable, "-m", "pytest"] + case_list

    # -s / -v
    if not c.capture:
        cmd.append("-s")
    if c.verbose:
        cmd.append("-v")

    # xdist: workers = "" or "0" disables
    workers = c.workers.strip()
    if workers and workers != "0":
        cmd += ["-n", workers]
        if c.dist:
            cmd += [f"--dist={c.dist}"]

    # allure results
    cmd += [f"--alluredir={c.allure_results_dir}"]
    if c.clean_allure:
        cmd.append("--clean-alluredir")

    # mark / keyword
    if c.mark:
        cmd += ["-m", c.mark]
    if c.keyword:
        cmd += ["-k", c.keyword]

    # reruns / maxfail（依赖插件）
    if c.reruns > 0:
        cmd += ["--reruns", str(c.reruns)]
        if c.reruns_delay > 0:
            cmd += ["--reruns-delay", str(c.reruns_delay)]
    if c.maxfail > 0:
        cmd += ["--maxfail", str(c.maxfail)]

    return cmd


def run_pytest(cmd: list[str], c: RunnerConfig) -> int:
    os.makedirs(c.allure_results_dir, exist_ok=True)

    logger.info(f"=== Base Dir === {c.base_dir}")
    logger.info(f"=== Test Dir === {c.test_dir}")
    logger.info(f"=== Allure Results Dir === {c.allure_results_dir}")
    logger.info(f"=== Python === {sys.executable}")
    logger.info(f"=== PID === {os.getpid()}")
    logger.info(f"=== CMD === {' '.join(cmd)}")

    result = subprocess.run(cmd)
    return result.returncode


def find_allure_bin(c: RunnerConfig) -> str:
    """
    优先级：
    customer_segmentation) config.ini [allure] bin
    2) 环境变量 ALLURE_BIN
    3) PATH: allure / allure.bat
    """
    if c.allure_bin:
        return c.allure_bin

    env_bin = os.environ.get("ALLURE_BIN", "").strip()
    if env_bin:
        return env_bin

    # Windows: allure.bat; *nix: allure
    for name in ("allure", "allure.bat"):
        p = shutil.which(name)
        if p:
            return p

    raise RuntimeError("找不到 Allure 可执行文件：请配置 PATH，或设置 ALLURE_BIN，或在 config.ini 里写 [allure] bin")


def generate_allure_html(allure_bin: str, results_dir: str, report_dir: str) -> None:
    os.makedirs(report_dir, exist_ok=True)
    subprocess.run([allure_bin, "generate", results_dir, "-o", report_dir, "--clean"], check=True)
    logger.info("Allure HTML 报告生成成功")


def revise_report_title(c: RunnerConfig, report_dir: str) -> None:
    index_file = os.path.join(report_dir, "index.html")
    if not os.path.exists(index_file):
        raise FileNotFoundError(f"未找到报告文件: {index_file}")

    # 你原来用的是 set_windows_title + config_title，这里保留
    AllureRevise.set_windows_title(f"{c.report_name}_REPORT", report_dir)
    AllureRevise.config_title(c.report_name, report_dir)
    logger.info("报告标题修改完成")


def write_open_report_bat(report_dir: str) -> None:
    # Windows 友好：双击打开
    bat_path = os.path.join(report_dir, "查看报告.bat")
    with open(bat_path, "w", encoding="utf-8") as f:
        f.write("allure open ./")
    logger.info(f"已生成脚本：{bat_path}")


def zip_report(report_dir: str, out_zip_base: str) -> str:
    """
    out_zip_base: 不要带 .zip 后缀（shutil.make_archive 会自动加）
    """
    zip_path = shutil.make_archive(base_name=out_zip_base, format="zip", root_dir=report_dir)
    logger.info(f"报告压缩完成：{zip_path}")
    return zip_path


def cleanup_results_dir(results_dir: str) -> None:
    if os.path.exists(results_dir):
        shutil.rmtree(results_dir, ignore_errors=True)
        logger.info(f"已清理临时结果目录：{results_dir}")


# -----------------------------
# main
# -----------------------------
def main() -> int:
    c = load_config()
    os.chdir(c.base_dir)

    time_local = time.strftime("%Y_%m_%d_%H_%M_%S", time.localtime())
    logger.info(f"启动测试，当前时间：{time_local}")

    # 本次报告目录：testreport/2026_02_28_15_30_00
    report_dir = os.path.join(c.reports_root_dir, time_local)
    logger.info(f"报告将保存到：{report_dir}")

    # from automation.app.core.login_service import login_and_save_token
    # #先登录，写入最新鲜的token
    #
    # login_and_save_token()

    # #清理缓存
    # from automation.app.core.runtime_context import RuntimeContext
    # RuntimeContext.clear()


    # customer_segmentation) run pytest
    cmd = build_pytest_cmd(c)
    exit_code = run_pytest(cmd, c)
    logger.info(f"pytest 执行完毕，exit_code={exit_code}")

    # 2) generate html
    allure_bin = find_allure_bin(c)
    generate_allure_html(allure_bin, c.allure_results_dir, report_dir)

    # 3) revise title
    if c.revise_title:
        revise_report_title(c, report_dir)

    # 4) helper open script
    if os.name == "nt":
        write_open_report_bat(report_dir)

    # 5) zip
    if c.zip_report:
        zip_base = os.path.join(c.allure_results_dir, f"测试报告{time_local}")
        zip_report(report_dir, zip_base)

    # 6) cleanup
    if c.cleanup_results:
        cleanup_results_dir(c.allure_results_dir)

    # 退出码以 pytest 为准（Jenkins 就按这个判断红绿灯）
    return exit_code


if __name__ == "__main__":
    sys.exit(main())