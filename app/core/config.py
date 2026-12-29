
import os
from pathlib import Path

from dotenv import load_dotenv


# 项目根目录：QwenOps/
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 加载项目根目录下的 .env
load_dotenv(PROJECT_ROOT / ".env")


def get_int(name: str, default: int) -> int:
    """读取整数配置。"""
    value = os.getenv(name)

    if value is None:
        return default

    try:
        result = int(value)
    except ValueError as exc:
        raise ValueError(
            f"环境变量 {name} 必须是整数，当前值：{value}"
        ) from exc

    if result <= 0:
        raise ValueError(
            f"环境变量 {name} 必须大于 0，当前值：{value}"
        )

    return result


def get_float(name: str, default: float) -> float:
    """读取浮点数配置。"""
    value = os.getenv(name)

    if value is None:
        return default

    try:
        result = float(value)
    except ValueError as exc:
        raise ValueError(
            f"环境变量 {name} 必须是数字，当前值：{value}"
        ) from exc

    return result


OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://127.0.0.1:11434"
).rstrip("/")

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen3.5:2b"
)

OLLAMA_NUM_CTX = get_int("OLLAMA_NUM_CTX", 8192)

OLLAMA_TEMPERATURE = get_float(
    "OLLAMA_TEMPERATURE",
    0.2
)

OLLAMA_KEEP_ALIVE = os.getenv(
    "OLLAMA_KEEP_ALIVE",
    "5m"
)

OLLAMA_CONNECT_TIMEOUT = get_int(
    "OLLAMA_CONNECT_TIMEOUT",
    5
)

OLLAMA_READ_TIMEOUT = get_int(
    "OLLAMA_READ_TIMEOUT",
    600
)

