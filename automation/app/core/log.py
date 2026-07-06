
import logging
import os
from logging.handlers import TimedRotatingFileHandler

# 日志保存路径
path_base = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
path = os.path.join(path_base, "artifacts/logs")
os.makedirs(path, exist_ok=True)


def get_worker_id():
    """
    pytest-xdist 下：PYTEST_XDIST_WORKER = 'gw0'/'gw1'/...
    单进程运行：没有这个环境变量，就用 'master'
    """
    return os.environ.get("PYTEST_XDIST_WORKER", "master")


def log():
    worker = get_worker_id()

    #  每个进程用不同 logger 名字（避免互相抢 handler）
    logger = logging.getLogger(f"test.{worker}")

    #  关键：不向 root 传递，避免 hasHandlers() 被 root 干扰
    logger.propagate = False
    logger.setLevel(logging.DEBUG)

    #  只检查“自己身上”的 handlers，别用 hasHandlers()
    if logger.handlers:
        return logger

    fmt = logging.Formatter("日志:%(asctime)s - 级别:%(levelname)s - %(message)s")

    # 控制台输出（每个进程都能在控制台看到带 worker 的提示）
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    #  每个进程一个文件：log_gw0.log / log_gw1.log / log_master.log
    log_file = os.path.join(path, f"log_{worker}.log")

    fh = TimedRotatingFileHandler(
        filename=log_file,
        when="H",
        interval=5,          # 你调试用 5 秒 OK，线上建议 H/D
        backupCount=100,
        encoding="utf-8",
        delay=True
    )
    fh.suffix = "%Y-%m-%d-%H-%M-%S"
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    # 额外：让日志里出现 worker，排查时一眼就懂是谁写的
    logger.info(f"[logger init] worker={worker}, file={log_file}")

    return logger


# 单例 logger（每个进程都会初始化各自的单例）
logger = log()


if __name__ == "__main__":
    logger.info("我是info")
    logger.debug("debug")
    logger.error("error")
    logger.warning("warning")
    logger.critical("critical")
