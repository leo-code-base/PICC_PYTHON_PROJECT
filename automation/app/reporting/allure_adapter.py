# ============================================allure_json===========================
#allure_adapter.py
import json
import traceback
from typing import Any, Optional

# 关键：允许没有安装 allure 也能跑（不报错）
try:
    import allure as _allure
except Exception:
    _allure = None
def _safe_json(obj: Any) -> str:
    """把对象安全转成格式化 JSON 字符串"""
    try:
        return json.dumps(obj, ensure_ascii=False, indent=2, default=str)
    except Exception:
        return str(obj)
def _try_parse_json(text: str) -> Optional[Any]:
    """
    尝试把字符串解析为 JSON 对象。
    兼容：
    customer_segmentation) 正常 JSON: {"a":customer_segmentation} / [customer_segmentation,2]
    2) 被转义的 JSON: "{\"a\":customer_segmentation}"
    3) 双重转义（常见于你截图里那种）："{\\\"a\\\":customer_segmentation}"
    """
    if not isinstance(text, str):
        return None

    s = text.strip()
    if not s:
        return None

    # 第一轮：直接 loads
    try:
        return json.loads(s)
    except Exception:
        pass

    # 第二轮：尝试“去一层引号”
    try:
        s2 = s.strip().strip('"').strip("'")
        return json.loads(s2)
    except Exception:
        pass

    # 第三轮：尝试 unicode_escape 反转义（处理 \" 和 \\\" 这种）
    try:
        unescaped = bytes(s, "utf-8").decode("unicode_escape")
        unescaped = unescaped.strip().strip('"').strip("'")
        return json.loads(unescaped)
    except Exception:
        return None
class AllureAdapter:
    """
    Allure 友好适配器：
    - 没装 allure：所有方法静默跳过，测试照跑
    - 装了 allure：提供 step / attach / 失败时关键日志输出
    """
    def __init__(self, enable: bool = True, attach_on_pass: bool = False):
        self.enable = enable and (_allure is not None)
        self.attach_on_pass = attach_on_pass
        self._logs = []

    # ========= step =========
    def step(self, title: str):
        if not self.enable:
            return _DummyCtx()
        return _allure.step(title)

    # ========= logging buffer =========
    def log(self, msg: str):
        # 关键日志缓冲：失败时一次性输出到 Allure
        self._logs.append(str(msg))

    def flush_logs(self, failed: bool):
        if not self.enable:
            return
        if failed or self.attach_on_pass:
            if self._logs:
                _allure.attach(
                    "\n".join(self._logs),
                    name="关键日志",
                    attachment_type=_allure.attachment_type.TEXT
                )
                self._logs.clear()  #  建议清掉，避免后续 case 串日志

    # ========= attach =========
    def attach_text(self, name: str, content):
        """只用于纯文本（日志/说明）。"""
        if not self.enable:
            return
        _allure.attach(
            str(content),
            name=name,
            attachment_type=_allure.attachment_type.TEXT
        )

    def attach_json(self, name: str, obj):
        """
        JSON 附件：支持 dict/list，也支持 JSON 字符串（含转义）。
        如果传入字符串但解析失败，会降级为 TEXT（避免 Allure 显示怪异）。
        """
        if not self.enable:
            return

        if isinstance(obj, str):
            parsed = _try_parse_json(obj)
            if parsed is None:
                # 解析不了就别硬贴 JSON，直接当文本（更可控）
                return self.attach_text(name, obj)
            obj = parsed

        _allure.attach(
            _safe_json(obj),
            name=name,
            attachment_type=_allure.attachment_type.JSON
        )

    def attach_any(self, name: str, content):
        """
         推荐统一入口：自动识别 JSON / TEXT
        以后业务侧尽量只调用 attach_any，避免把 JSON 走到 attach_text。
        """
        if not self.enable:
            return

        if isinstance(content, (dict, list)):
            return self.attach_json(name, content)

        if isinstance(content, str):
            parsed = _try_parse_json(content)
            if parsed is not None:
                return self.attach_json(name, parsed)

        return self.attach_text(name, content)

    def attach_exception(self, e: Exception):
        if not self.enable:
            return
        _allure.attach(
            "".join(traceback.format_exception(type(e), e, e.__traceback__)),
            name="异常堆栈",
            attachment_type=_allure.attachment_type.TEXT
        )
class _DummyCtx:
    """没装 allure 时用于 with 的空上下文"""
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False




