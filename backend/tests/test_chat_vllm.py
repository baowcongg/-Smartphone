"""POST /api/chat when VLLM_BASE_URL is set: a scripted OpenAI-style stub replaces the vLLM server."""
import json
from types import SimpleNamespace

import httpx
import openai
import pytest
from fastapi.testclient import TestClient

from app.api.v1.chat import get_chat_client, rate_limiter
from app.db.session import get_conn
from app.main import app
from tests.conftest import build_fixture_conn

MODEL = "test-model"


def text_reply(text: str):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text, tool_calls=None))])


def tool_reply(name: str, arguments: str):
    call = SimpleNamespace(id="call_1", function=SimpleNamespace(name=name, arguments=arguments))
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=None, tool_calls=[call]))])


class StubClient:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls: list[dict] = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        response = self._responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


@pytest.fixture
def make_client(monkeypatch):
    monkeypatch.setenv("VLLM_BASE_URL", "https://vllm.example/v1")
    monkeypatch.setenv("VLLM_MODEL", MODEL)
    conn = build_fixture_conn()

    def make(stub):
        def override_conn():
            yield conn

        app.dependency_overrides[get_conn] = override_conn
        app.dependency_overrides[get_chat_client] = lambda: stub
        return TestClient(app)

    yield make
    app.dependency_overrides.clear()
    rate_limiter._hits.clear()
    conn.close()


def post(client, message="xin chào"):
    return client.post("/api/chat", json={"message": message, "session_id": "vllm-session"})


def test_plain_reply_uses_configured_model_and_system_prompt(make_client):
    stub = StubClient([text_reply("Chào bạn!")])
    res = post(make_client(stub))
    assert res.json() == {"reply": "Chào bạn!", "products": [], "sources": []}
    assert stub.calls[0]["model"] == MODEL
    assert stub.calls[0]["messages"][0]["role"] == "system"
    assert stub.calls[0]["messages"][-1] == {"role": "user", "content": "xin chào"}


def test_search_tool_call_returns_product_cards(make_client):
    stub = StubClient([tool_reply("search_products", json.dumps({"brand": "Samsung"})), text_reply("Có Galaxy S24 nhé.")])
    body = post(make_client(stub), "có samsung không").json()
    assert body["reply"] == "Có Galaxy S24 nhé."
    assert [p["model"] for p in body["products"]] == ["Galaxy S24"]
    tool_msg = stub.calls[1]["messages"][-1]
    assert tool_msg["role"] == "tool" and tool_msg["tool_call_id"] == "call_1"
    assert "Galaxy S24" in json.loads(tool_msg["content"])["result"]


def test_malformed_tool_arguments_are_reported_to_model(make_client):
    stub = StubClient([tool_reply("search_products", "{not json"), text_reply("xin lỗi")])
    assert post(make_client(stub)).status_code == 200
    assert "error" in json.loads(stub.calls[1]["messages"][-1]["content"])


def test_tool_loop_is_capped_then_tools_removed(make_client):
    stub = StubClient([tool_reply("search_products", "{}")] * 4 + [text_reply("tổng kết")])
    assert post(make_client(stub)).json()["reply"] == "tổng kết"
    assert len(stub.calls) == 5
    assert "tools" in stub.calls[0] and "tools" not in stub.calls[-1]


def test_tool_call_on_last_round_is_ignored(make_client):
    stub = StubClient([tool_reply("search_products", "{}")] * 5)
    res = post(make_client(stub))
    assert res.status_code == 200 and res.json()["reply"]


def test_vllm_outage_falls_back_to_catalog(make_client):
    err = openai.APIConnectionError(request=httpx.Request("POST", "https://vllm.example/v1/chat/completions"))
    res = post(make_client(StubClient([err])), "có samsung không")
    assert res.status_code == 200 and res.json()["reply"]


def test_reply_without_tool_call_still_gets_live_prices_and_a_card(make_client):
    stub = StubClient([text_reply("iPhone 15 giá 20.000.000đ, còn hàng.")])
    body = post(make_client(stub), "iPhone 15 giá bao nhiêu?").json()
    system = stub.calls[0]["messages"][0]["content"]
    assert "iPhone 15 6GB/128GB: 20.000.000đ" in system
    assert [p["model"] for p in body["products"]] == ["iPhone 15"]
