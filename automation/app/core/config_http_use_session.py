
import ast
import json
import os
import threading
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

# 第三方
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 自定义
from automation.app.data_engine.read_config import ReadConfig
from automation.app.reporting.allure_adapter import AllureAdapter
from automation.app.core.log import logger
# =========================

import os
import mimetypes
import inspect
from pathlib import Path
from typing import Any, Dict

import requests


#=============
# Utils
# =========================
def build_api_base_url(protocol: str, host: str, port: str, path: str) -> str:
    if port and path:
        return f"{protocol}://{host}:{port}{path}"
    if path:
        return f"{protocol}://{host}{path}"
    return f"{protocol}://{host}"

import ast
import json
from typing import Any


def safe_parse(x: Any, default=None) -> Any:
    """
    支持:
    - dict / list: 直接返回
    - Python字面量字符串: 例如 "{'a': customer_segmentation}" / "['a', 'b']"
    - JSON字符串: 例如 '{"a":customer_segmentation}' / '["a","b"]'
    - 普通字符串: 解析失败时原样返回
    """
    if default is None:
        default = {}

    if x is None:
        return default

    if isinstance(x, (dict, list)):
        return x

    if isinstance(x, str):
        s = x.strip()
        if not s:
            return default

        try:
            return ast.literal_eval(s)
        except Exception:
            pass

        try:
            return json.loads(s)
        except Exception:
            pass

        # 重点：普通字符串直接返回
        return s

    return x


def _get_int(rf: ReadConfig, section: str, key: str, default: int) -> int:
    try:
        return int(rf.get_config(section, key))
    except Exception:
        return default


def _get_float(rf: ReadConfig, section: str, key: str, default: float) -> float:
    try:
        return float(rf.get_config(section, key))
    except Exception:
        return default


def _get_bool_int(rf: ReadConfig, section: str, key: str, default: int = 0) -> bool:
    try:
        return int(rf.get_config(section, key)) == 1
    except Exception:
        return default == 1


# =========================
# Debug
# =========================
def debug_conn_reuse(resp, session, url):
    print("\n===== 复用验证 =====")
    logger.info("===== 复用验证 =====")
    print("request_url:", url)
    logger.info(f"request_url===={url}")
    print("final_url:", getattr(resp, "url", None))
    logger.info(f"final_url===={getattr(resp, 'url', None)}")
    print("status:", getattr(resp, "status_code", None))
    logger.info(f"status===={getattr(resp, 'status_code', None)}")
    print("history:", [r.status_code for r in getattr(resp, "history", [])])
    logger.info(f"history===={[r.status_code for r in getattr(resp, 'history', [])]}")

    conn = getattr(resp.raw, "_connection", None)
    print("conn_obj_id:", id(conn), "conn:", conn)
    logger.info(f"conn_obj_id===={id(conn)}, conn===={conn}")

    adapter = session.get_adapter(url)
    pm = adapter.poolmanager
    pools = pm.pools
    with pools.lock:
        items = list(getattr(pools, "_container", {}).items())

    print("pool_count:", len(items))
    logger.info(f"pool_count===={len(items)}")
    for key, pool in items:
        print("host:", key)
        logger.info(f"host===={key}")
        print("num_connections:", getattr(pool, "num_connections", None))
        logger.info(f"num_connections===={getattr(pool, 'num_connections', None)}")
        print("maxsize:", getattr(pool.pool, "maxsize", None))
        logger.info(f"maxsize===={getattr(pool.pool, 'maxsize', None)}")


# =========================
# Session工厂层
# =========================
class _SessionFactory:
    _lock = threading.Lock()
    _session: Optional[requests.Session] = None
    _sig: Optional[str] = None

    _timeout: Tuple[float, float] = (5.0, 20.0)
    _debug_pool: bool = False

    @classmethod
    def get_session(cls) -> tuple[requests.Session, Tuple[float, float], bool]:
        rf = ReadConfig()

        connect_timeout = _get_float(rf, "HTTP", "connect_timeout", 5.0)
        read_timeout = _get_float(rf, "HTTP", "read_timeout", 20.0)
        pool_connections = _get_int(rf, "HTTP", "pool_connections", 50)
        pool_maxsize = _get_int(rf, "HTTP", "pool_maxsize", 100)
        retries = _get_int(rf, "HTTP", "retries", 0)
        backoff_factor = _get_float(rf, "HTTP", "backoff_factor", 0.1)
        debug_pool = _get_bool_int(rf, "HTTP", "debug_pool", 0)

        timeout = (connect_timeout, read_timeout)
        sig = f"pc={pool_connections}|pm={pool_maxsize}|r={retries}|b={backoff_factor}"

        with cls._lock:
            if cls._session is not None and cls._sig == sig:
                cls._timeout = timeout
                cls._debug_pool = debug_pool
                return cls._session, cls._timeout, cls._debug_pool

            s = requests.Session()

            retry = Retry(
                total=retries,
                connect=retries,
                read=retries,
                status=retries,
                backoff_factor=backoff_factor,
                status_forcelist=(429, 500, 502, 503, 504),
                allowed_methods=frozenset(["GET", "POST", "PUT", "DELETE", "PATCH"]),
                raise_on_status=False,
            )

            adapter = HTTPAdapter(
                pool_connections=pool_connections,
                pool_maxsize=pool_maxsize,
                max_retries=retry,
            )
            s.mount("http://", adapter)
            s.mount("https://", adapter)

            cls._session = s
            cls._sig = sig
            cls._timeout = timeout
            cls._debug_pool = debug_pool
            return cls._session, cls._timeout, cls._debug_pool



class ConfigHttp:
    def __init__(
        self,
        dic: Dict[str, Any],
        allure_on: bool = True,
        allure_attach_on_pass: bool = False
    ):
        self.dic = dic

        rf = ReadConfig()
        protocol = rf.get_config("API_HOST", "procotol")
        host = rf.get_config("API_HOST", "api_host")
        port = rf.get_config("API_HOST", "port")

        path = dic.get("path") or ""
        self.url = build_api_base_url(protocol, host, port, path)

        self.method = str(dic.get("method", "get")).lower().strip()
        self.content_type = str(dic.get("contentType", "json")).lower().strip()

        self.headers = safe_parse(dic.get("header"), default={})
        self.payload = safe_parse(dic.get("value"), default={})
        self.files_config = safe_parse(dic.get("files"), default={})

        self.download_flag = str(dic.get("download_flag", "N")).strip().upper() == "Y"
        self.save_path = str(dic.get("save_path", "")).strip()
        self.file_assert = safe_parse(dic.get("file_assert"), default={})

        self.session, self.timeout, self.debug_pool = _SessionFactory.get_session()
        self.allure = AllureAdapter(enable=allure_on, attach_on_pass=allure_attach_on_pass)

        print("DEBUG_POOL from config =", self.debug_pool)

    def run(self):
        failed = False
        case_name = self.dic.get("title") or self.dic.get("name") or self.url

        with self.allure.step(f"接口请求: {case_name}"):
            self.allure.attach_json("请求信息", {
                "url": self.url,
                "method": self.method,
                "contentType": self.content_type,
                "headers": self.headers,
                "payload": self.payload,
                "files": self.files_config,
                "download_flag": self.download_flag,
                "save_path": self.save_path,
                "file_assert": self.file_assert,
                "timeout(connect,read)": self.timeout,
            })

            try:
                resp = self._send()

                if self.download_flag:
                    saved_file = self._save_download_file(resp)
                    self._assert_file(saved_file)

                    self.allure.attach_json("下载文件信息", {
                        "saved_file": saved_file,
                        "file_assert": self.file_assert,
                    })

                    self.allure.attach_json("响应信息", {
                        "status_code": getattr(resp, "status_code", None),
                        "headers": dict(getattr(resp, "headers", {}) or {}),
                        "body": f"[文件下载场景] 文件已保存到: {saved_file}"
                    })
                else:
                    body = self._try_body(resp)
                    self.allure.attach_json("响应信息", {
                        "status_code": getattr(resp, "status_code", None),
                        "headers": dict(getattr(resp, "headers", {}) or {}),
                        "body": body,
                    })

                if self.debug_pool:
                    try:
                        resp.close()
                    except Exception:
                        pass

                return resp

            except Exception as e:
                failed = True
                self.allure.attach_exception(e)
                raise
            finally:
                self.allure.flush_logs(failed=failed)

    def _send(self) -> requests.Response:
        timeout = self.timeout

        if self.method == "get":
            params = self.payload if isinstance(self.payload, dict) else None
            resp = self.session.request(
                method="GET",
                url=self.url,
                params=params,
                headers=self.headers,
                timeout=timeout,
                stream=self.download_flag,
            )

            if not self.download_flag:
                _ = resp.content
                debug_conn_reuse(resp, self.session, self.url)

            return resp

        if self.method == "post":
            return self._send_post(timeout)

        raise ValueError(f"Unsupported method/contentType: {self.method}/{self.content_type}")

    def _send_post(self, timeout) -> requests.Response:
        print("WORKER PID =", os.getpid(), "URL =", self.url)
        logger.info(f"WORKER PID={os.getpid()}")
        logger.info(f"URL={self.url}")
        print("PID=", os.getpid(), "XDIST_WORKER=", os.environ.get("PYTEST_XDIST_WORKER"))
        print("CALLER=", inspect.stack()[2].function, "FILE=", inspect.stack()[2].filename)
        print(f"特殊打印header={self.headers}")

        files = None
        ct = str(self.content_type or "").strip().lower()

        try:
            # customer_segmentation. form 表单
            if ct == "form":
                resp = self.session.request(
                    method="POST",
                    url=self.url,
                    data=self.payload,
                    headers=self.headers,
                    timeout=timeout,
                    stream=self.download_flag,
                )

            # 2. multipart 文件上传
            elif ct in ("multipart", "multipart/form-data", "form-data"):
                files = self._build_files_for_requests()

                # multipart 时，不要自己传 Content-Type
                headers = dict(self.headers or {})
                headers.pop("Content-Type", None)
                headers.pop("content-type", None)

                debug_files = {}
                if files:
                    for k, v in files.items():
                        debug_files[k] = {
                            "filename": v[0] if len(v) >= 1 else None,
                            "file_path": getattr(v[1], "name", None) if len(v) >= 2 else None,
                            "content_type": v[2] if len(v) >= 3 else None,
                        }

                logger.info(f"multipart url={self.url}")
                logger.info(f"multipart headers={headers}")
                logger.info(f"multipart payload={self.payload}")
                logger.info(f"multipart files={debug_files}")

                resp = self.session.request(
                    method="POST",
                    url=self.url,
                    data=self.payload,     # 普通字段
                    files=files,           # 上传文件
                    headers=headers,
                    timeout=timeout,
                    stream=self.download_flag,
                )

                logger.info(f"multipart status_code={resp.status_code}")
                try:
                    logger.info(f"multipart response_text={resp.text}")
                except Exception:
                    pass

            # 3. 默认 json
            else:
                resp = self.session.request(
                    method="POST",
                    url=self.url,
                    json=self.payload,
                    headers=self.headers,
                    timeout=timeout,
                    stream=self.download_flag,
                )

            print(">>> POST请求已发送:", self.url)

            if not self.download_flag:
                _ = resp.content
                debug_conn_reuse(resp, self.session, self.url)

            return resp

        finally:
            self._close_files(files)

    def _build_files_for_requests(self):
        """
        支持两种写法：

        customer_segmentation. 简写
        {"file": "D:/testdata/test_mobile.csv"}

        2. 完整写法
        {
            "file": {
                "path": "D:/testdata/test_mobile.csv",
                "filename": "手机号模板.csv",
                "content_type": "text/csv"
            }
        }
        """
        if not self.files_config:
            return None

        if not isinstance(self.files_config, dict):
            raise ValueError(f"files 字段必须是 dict，当前值: {self.files_config!r}")

        files = {}

        for field_name, file_item in self.files_config.items():
            if not file_item:
                continue

            # 简写
            if isinstance(file_item, str):
                file_path = file_item.strip()
                if not os.path.exists(file_path):
                    raise FileNotFoundError(f"上传文件不存在: field={field_name}, path={file_path}")

                fp = open(file_path, "rb")
                filename = os.path.basename(file_path)
                guessed_type, _ = mimetypes.guess_type(file_path)
                content_type = guessed_type or "application/octet-stream"

                files[field_name] = (filename, fp, content_type)
                continue

            # 完整写法
            if isinstance(file_item, dict):
                file_path = str(file_item.get("path", "")).strip()
                filename = str(file_item.get("filename", "")).strip()
                content_type = str(file_item.get("content_type", "")).strip()

                if not file_path:
                    raise ValueError(f"files.{field_name}.path 不能为空")

                if not os.path.exists(file_path):
                    raise FileNotFoundError(f"上传文件不存在: field={field_name}, path={file_path}")

                fp = open(file_path, "rb")

                if not filename:
                    filename = os.path.basename(file_path)

                if not content_type:
                    guessed_type, _ = mimetypes.guess_type(file_path)
                    content_type = guessed_type or "application/octet-stream"

                files[field_name] = (filename, fp, content_type)
                continue

            raise ValueError(
                f"files 字段格式不支持: field={field_name}, value={file_item!r}，"
                f"请使用字符串路径或 dict(path/filename/content_type)"
            )

        return files

    def _close_files(self, files):
        if not files:
            return

        for _, file_value in files.items():
            try:
                if isinstance(file_value, tuple) and len(file_value) >= 2:
                    fp = file_value[1]
                    if fp:
                        fp.close()
            except Exception:
                pass

    def _save_download_file(self, resp: requests.Response) -> str:
        if not self.save_path:
            raise ValueError("download_flag=Y 时，save_path 不能为空")

        save_path = Path(self.save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)

        with open(save_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        logger.info(f"下载文件已保存: {save_path}")

        try:
            resp.close()
        except Exception:
            pass

        return str(save_path)

    def _assert_file(self, file_path: str):
        if not self.file_assert:
            return

        with open(file_path, "rb") as f:
            raw = f.read()

        if self.file_assert.get("not_empty"):
            assert len(raw) > 0, f"下载文件为空: {file_path}"

        contains = self.file_assert.get("contains", [])
        not_contains = self.file_assert.get("not_contains", [])

        if isinstance(contains, str):
            contains = [contains]
        if isinstance(not_contains, str):
            not_contains = [not_contains]

        if contains or not_contains:
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                text = raw.decode("utf-8", errors="ignore")

            for item in contains:
                assert item in text, f"文件中未找到内容: {item}"

            for item in not_contains:
                assert item not in text, f"文件中包含不应出现的内容: {item}"

    def _try_body(self, resp: requests.Response):
        try:
            return resp.json()
        except Exception:
            try:
                return resp.text
            except Exception:
                return None









