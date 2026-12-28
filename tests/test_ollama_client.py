
import json

import pytest

from app.core import ollama_client


class FakeResponse:
    """模拟 requests.Response。"""

    def __init__(self, chunks=None, data=None):
        self.chunks = chunks or []
        self.data = data or {}
        self.encoding = None
        self.text = ""

    def raise_for_status(self):
        pass

    def json(self):
        return self.data

    def iter_lines(self, decode_unicode=True):
        for chunk in self.chunks:
            yield json.dumps(chunk, ensure_ascii=False)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        pass


@pytest.mark.parametrize(
    "done_reason",
    ["stop", "length"]
)
def test_ask_qwen_returns_complete_answer(
    monkeypatch,
    done_reason
):
    """验证多个文本片段能正确拼接并返回。"""

    # 模拟 Ollama 健康检查
    def fake_get(*args, **kwargs):
        return FakeResponse(
            data={"version": "test"}
        )

    # 模拟模型分段输出
    def fake_post(*args, **kwargs):
        chunks = [
            {
                "message": {
                    "content": "第一段"
                },
                "done": False
            },
            {
                "message": {
                    "content": "第二段"
                },
                "done": False
            },
            {
                "message": {
                    "content": "第三段"
                },
                "done": False
            },
            {
                "done": True,
                "done_reason": done_reason
            }
        ]

        return FakeResponse(chunks=chunks)

    monkeypatch.setattr(
        ollama_client.requests,
        "get",
        fake_get
    )

    monkeypatch.setattr(
        ollama_client.requests,
        "post",
        fake_post
    )

    result = ollama_client.ask_qwen(
        "测试问题",
        deep_thinking=False
    )

    assert result == "第一段第二段第三段"

