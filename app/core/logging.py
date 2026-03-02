import logging
import sys
import uuid


def new_trace_id() -> str:
    return str(uuid.uuid4())


def get_logger(name: str = "finance_agent") -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    fmt = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s trace_id=%(trace_id)s %(message)s"
    )
    handler.setFormatter(fmt)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


class TraceAdapter(logging.LoggerAdapter):
    def process(self, msg, kwargs):
        extra = kwargs.get("extra", {})
        extra.setdefault("trace_id", self.extra.get("trace_id", "n/a"))
        kwargs["extra"] = extra
        return msg, kwargs
