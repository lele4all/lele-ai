"""A fake Chat Completions server. It returns prepared replies and records every request it receives."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def text_reply(text, finish_reason="stop"):
    return completion({"role": "assistant", "content": text}, finish_reason)


def tool_reply(name, arguments):
    call = {"id": "call_1", "type": "function", "function": {"name": name, "arguments": json.dumps(arguments)}}
    return completion({"role": "assistant", "content": "", "tool_calls": [call]}, "tool_calls")


def completion(message, finish_reason):
    return {
        "id": "fake", "object": "chat.completion", "created": 0, "model": "fake",
        "choices": [{"index": 0, "message": message, "finish_reason": finish_reason}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
    }


class FakeModel:
    """Return each prepared reply once, in order. When none is left, return "ok"."""

    def __init__(self):
        self.replies = []
        self.requests = []
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                owner.requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                body = json.dumps(owner.replies.pop(0) if owner.replies else text_reply("ok")).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.root = f"http://127.0.0.1:{self.server.server_port}"
        self.environment = {
            "LLM_BASE_URL": f"{self.root}/v1", "LLM_API_KEY": "fake", "LLM_MODEL": "fake", "LLM_REASONING_EFFORT": "none",
        }
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def prepare(self, *replies):
        self.replies = list(replies)
        self.requests = []

    def close(self):
        self.server.shutdown()
        self.server.server_close()
