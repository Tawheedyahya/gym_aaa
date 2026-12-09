import logging
import time
from contextvars import ContextVar
from pathlib import Path

trace_id_var: ContextVar[str] = ContextVar("trace_id", default="-")

BASE: Path = Path(__file__).resolve().parents[3]
LOG_DIR: Path = BASE / "app" / "logs"
LOG_FORMAT: str = "%(asctime)s %(levelname)s [%(trace_id)s] %(name)s: %(message)s"


class UTCFormatter(logging.Formatter):
    converter = time.gmtime

    def formatTime(self, record: logging.LogRecord, datefmt: str | None = None) -> str:
        base = time.strftime("%Y-%m-%dT%H:%M:%S", self.converter(record.created))
        return f"{base}.{int(record.msecs):03d}Z"


def add_trace_id(record: logging.LogRecord) -> bool:
    record.trace_id = trace_id_var.get()
    return True


def file_handler(file_name: str) -> logging.FileHandler:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(LOG_DIR / file_name, encoding="utf-8")
    handler.addFilter(add_trace_id)
    handler.setFormatter(UTCFormatter(LOG_FORMAT))
    return handler


def setup_logging(file_name: str) -> None:
    logging.basicConfig(level=logging.INFO, handlers=[file_handler(file_name)])


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        logger.addHandler(file_handler(f"{name}.log"))
        logger.propagate = False
    return logger