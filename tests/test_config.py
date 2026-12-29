
import pytest

from app.core.config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_NUM_CTX,
    OLLAMA_TEMPERATURE,
    OLLAMA_KEEP_ALIVE,
    OLLAMA_CONNECT_TIMEOUT,
    OLLAMA_READ_TIMEOUT,
    get_int,
    get_float,
)


def test_default_config_values():
    """验证当前项目配置能够正确加载。"""
    assert OLLAMA_BASE_URL == "http://127.0.0.1:11434"
    assert OLLAMA_MODEL == "qwen3.5:2b"
    assert OLLAMA_NUM_CTX == 8192
    assert OLLAMA_TEMPERATURE == 0.2
    assert OLLAMA_KEEP_ALIVE == "5m"
    assert OLLAMA_CONNECT_TIMEOUT == 5
    assert OLLAMA_READ_TIMEOUT == 600


def test_get_int_valid_value(monkeypatch):
    """验证整数配置读取。"""
    monkeypatch.setenv("TEST_INT", "128")

    assert get_int("TEST_INT", 10) == 128


def test_get_int_default_value(monkeypatch):
    """验证未设置整数配置时使用默认值。"""
    monkeypatch.delenv("TEST_INT", raising=False)

    assert get_int("TEST_INT", 10) == 10


def test_get_int_invalid_value(monkeypatch):
    """验证非法整数配置能够被拒绝。"""
    monkeypatch.setenv("TEST_INT", "abc")

    with pytest.raises(ValueError):
        get_int("TEST_INT", 10)


def test_get_int_non_positive_value(monkeypatch):
    """验证非正整数配置能够被拒绝。"""
    monkeypatch.setenv("TEST_INT", "0")

    with pytest.raises(ValueError):
        get_int("TEST_INT", 10)


def test_get_float_valid_value(monkeypatch):
    """验证浮点数配置读取。"""
    monkeypatch.setenv("TEST_FLOAT", "0.5")

    assert get_float("TEST_FLOAT", 0.2) == 0.5


def test_get_float_default_value(monkeypatch):
    """验证未设置浮点数配置时使用默认值。"""
    monkeypatch.delenv("TEST_FLOAT", raising=False)

    assert get_float("TEST_FLOAT", 0.2) == 0.2


def test_get_float_invalid_value(monkeypatch):
    """验证非法浮点数配置能够被拒绝。"""
    monkeypatch.setenv("TEST_FLOAT", "abc")

    with pytest.raises(ValueError):
        get_float("TEST_FLOAT", 0.2)

