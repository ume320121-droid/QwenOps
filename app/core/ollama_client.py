
import json
import time

import requests

from app.core.config import (
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
    OLLAMA_NUM_CTX,
    OLLAMA_TEMPERATURE,
    OLLAMA_KEEP_ALIVE,
    OLLAMA_CONNECT_TIMEOUT,
    OLLAMA_READ_TIMEOUT,
)


def ask_qwen(
    question: str,
    deep_thinking: bool = False,
    num_predict: int | None = None
) -> str | None:
    """
    流式调用本地 Ollama 模型。

    deep_thinking=False：快速模式
    deep_thinking=True：深度思考模式
    """

    if num_predict is None:
        num_predict = 4096 if deep_thinking else 3072

    url = f"{OLLAMA_BASE_URL}/api/chat"

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是一名专业的 Linux 运维工程师。"
                    "请基于事实和证据进行分析。"
                    "证据不足时明确说明，不要编造系统信息。"
                    "回答应结构清晰，避免不必要的重复。"
                )
            },
            {
                "role": "user",
                "content": question
            }
        ],
        "stream": True,
        "think": deep_thinking,
        "keep_alive": OLLAMA_KEEP_ALIVE,
        "options": {
            "temperature": OLLAMA_TEMPERATURE,
            "num_ctx": OLLAMA_NUM_CTX,
            "num_predict": num_predict
        }
    }

    start_time = time.perf_counter()

    mode_name = "深度诊断模式" if deep_thinking else "快速诊断模式"

    print(f"\n========== QwenOps {mode_name} ==========\n")

    print("[1/3] 正在连接 Ollama...", flush=True)

    try:
        health = requests.get(
            f"{OLLAMA_BASE_URL}/api/version",
            timeout=(
                OLLAMA_CONNECT_TIMEOUT,
                8
            )
        )
        health.raise_for_status()

        print(
            f"[2/3] Ollama 已连接，版本："
            f"{health.json().get('version', 'unknown')}",
            flush=True
        )

        print(
            f"[3/3] 正在调用模型：{OLLAMA_MODEL}",
            flush=True
        )

        print(
            f"思考模式：{'开启' if deep_thinking else '关闭'}",
            flush=True
        )

        print(
            f"最大生成长度：{num_predict} tokens\n",
            flush=True
        )

        with requests.post(
            url,
            json=payload,
            stream=True,
            timeout=(
                OLLAMA_CONNECT_TIMEOUT,
                OLLAMA_READ_TIMEOUT
            )
        ) as response:

            response.raise_for_status()
            response.encoding = "utf-8"

            showing_thinking = False
            showing_answer = False

            chunk_count = 0
            done_reason = "unknown"
            answer_parts = []

            for line in response.iter_lines(
                decode_unicode=True
            ):
                if not line:
                    continue

                chunk = json.loads(line)

                if chunk.get("error"):
                    raise RuntimeError(chunk["error"])

                message = chunk.get("message", {})

                thinking = message.get("thinking", "")
                content = message.get("content", "")

                if thinking and deep_thinking:
                    if not showing_thinking:
                        print(
                            "\n========== 模型思考内容 ==========\n",
                            flush=True
                        )
                        showing_thinking = True

                    print(thinking, end="", flush=True)

                if content:
                    if not showing_answer:
                        print(
                            "\n\n========== 最终回答 ==========\n",
                            flush=True
                        )
                        showing_answer = True

                    print(content, end="", flush=True)
                    answer_parts.append(content)
                    chunk_count += 1

                if chunk.get("done"):
                    done_reason = chunk.get(
                        "done_reason",
                        "unknown"
                    )
                    break

            elapsed = time.perf_counter() - start_time

            print("\n\n========== 调用完成 ==========")
            print(f"接收文本片段数：{chunk_count}")
            print(f"结束原因：{done_reason}")
            print(f"总耗时：{elapsed:.2f} 秒")

            if done_reason == "length":
                print(
                    "\n提示：模型达到最大生成长度，回答可能不完整。"
                )

            return "".join(answer_parts)

    except requests.exceptions.Timeout:
        print("\n请求超时：模型响应时间过长。")

    except requests.exceptions.ConnectionError as e:
        print(f"\n连接失败：{e}")

    except requests.exceptions.HTTPError as e:
        print(f"\nHTTP 请求错误：{e}")

        if e.response is not None:
            print(e.response.text[:1000])

    except (ValueError, json.JSONDecodeError) as e:
        print(f"\n响应解析失败：{e}")

    except RuntimeError as e:
        print(f"\n模型返回错误：{e}")


if __name__ == "__main__":

    question = """
    Linux 服务器 CPU 使用率持续达到 95%。

    请分析：
    1. 可能的故障原因。
    2. 应该使用哪些 Linux 排查命令？
    3. 如何定位具体的异常进程？
    4. 应该如何处理？
    5. 如何验证故障是否恢复？
    """

    ask_qwen(question, deep_thinking=False)

