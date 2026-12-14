"""Qwen-on-vLLM specifics: thinking text is stripped / switched off, and the reranker model reorders RAG chunks."""
import httpx
import pytest

from app.services import rag_model_reranker
from app.services.chat_service_vllm import run_vllm_chat_turn, strip_reasoning
from app.services.rag_context import select_chunks
from app.services.rag_retriever import RetrievedChunk
from tests.conftest import build_fixture_conn
from tests.test_chat_vllm import StubClient, text_reply

BATTERY = RetrievedChunk("products-samsung.md", 0, "Galaxy M35 pin 6000mAh, chơi game tốt.", 0.40)
GLASS = RetrievedChunk("catalog-accessory-cuong-luc.md", 0, "Kính cường lực iPhone 15.", 0.55)
CASE = RetrievedChunk("catalog-accessory-apple.md", 0, "Ốp lưng iPhone 15.", 0.50)


@pytest.mark.parametrize(
    ("raw", "clean"),
    [
        ("Chào bạn!", "Chào bạn!"),
        ("The user greets me.\n</think>\n\nChào bạn!", "Chào bạn!"),
        ("<think>\nreasoning\n</think>\n\nChào bạn!", "Chào bạn!"),
        ("reasoning only</think>", ""),
        (None, ""),
    ],
)
def test_strip_reasoning(raw, clean):
    assert strip_reasoning(raw) == clean


def test_chinese_slipped_into_a_vietnamese_reply_is_removed():
    stub = StubClient([text_reply("- Galaxy A15: 4.690.000đ -性价比较高的 RAM cao。")])
    reply, _ = run_vllm_chat_turn(stub, build_fixture_conn(), "m", [], "máy rẻ")
    assert reply == "- Galaxy A15: 4.690.000đ - RAM cao."


def test_thinking_stays_on_by_default_and_leaked_thoughts_are_removed():
    stub = StubClient([text_reply("Okay, the user says hi.\n</think>\n\nDạ chào bạn!")])
    reply, _ = run_vllm_chat_turn(stub, build_fixture_conn(), "m", [], "xin chào")
    assert reply == "Dạ chào bạn!"
    assert "extra_body" not in stub.calls[0]


def test_thinking_can_be_switched_off(monkeypatch):
    monkeypatch.setenv("VLLM_ENABLE_THINKING", "0")
    stub = StubClient([text_reply("ok")])
    run_vllm_chat_turn(stub, build_fixture_conn(), "m", [], "xin chào")
    assert stub.calls[0]["extra_body"] == {"chat_template_kwargs": {"enable_thinking": False}}


@pytest.fixture
def reranker_env(monkeypatch):
    monkeypatch.setenv("RERANK_BASE_URL", "https://vllm.example/rerank/v1")
    monkeypatch.setenv("RERANK_MODEL", "Qwen/Qwen3-Reranker-0.6B")
    monkeypatch.setenv("RAG_TOP_K", "2")


def test_reranker_model_orders_chunks_and_uses_qwen3_template(reranker_env, monkeypatch):
    sent = {}

    def fake_post(url, json, headers, timeout):
        sent.update(url=url, body=json)
        results = [{"index": 0, "relevance_score": 0.26}, {"index": 1, "relevance_score": 0.007},
                   {"index": 2, "relevance_score": 0.02}]
        return httpx.Response(200, json={"results": results}, request=httpx.Request("POST", url))

    monkeypatch.setattr(rag_model_reranker.httpx, "post", fake_post)
    chunks = select_chunks(lambda q: [BATTERY, GLASS, CASE], "máy nào pin trâu chơi game")
    assert [c.content for c in chunks] == [BATTERY.content, CASE.content]
    assert chunks[0].score == 0.26
    assert sent["url"] == "https://vllm.example/rerank/v1/rerank"
    assert "<Query>: máy nào pin trâu chơi game" in sent["body"]["query"]
    assert sent["body"]["documents"][0].startswith("<Document>: Galaxy M35")


def test_reranker_failure_falls_back_to_keyword_reranker(reranker_env, monkeypatch):
    def broken_post(*args, **kwargs):
        raise httpx.ConnectError("down")

    monkeypatch.setattr(rag_model_reranker.httpx, "post", broken_post)
    chunks = select_chunks(lambda q: [BATTERY, GLASS, CASE], "pin 6000mAh")
    assert len(chunks) == 2 and chunks[0].content == BATTERY.content


def test_text_search_puts_the_phone_before_accessories_named_after_it():
    from app.repositories.product_repository import search_products_by_text

    conn = build_fixture_conn()
    conn.execute(
        "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url, category) "
        "VALUES ('Cường lực', 'Kính cường lực iPhone 15', 0, 0, 'Trong suốt', 'new', 120000, 300, '/x.png', 'accessory')"
    )
    found = search_products_by_text(conn, "iphone 15", 5)
    assert found[0].model == "iPhone 15"
    assert "Kính cường lực iPhone 15" in [p.model for p in found]


def test_search_tool_defaults_to_phones_and_can_search_other_categories():
    from app.services.chat_tool_executor import execute_tool

    conn = build_fixture_conn()
    conn.execute(
        "INSERT INTO products (brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url, category) "
        "VALUES ('ASUS', 'Vivobook 15', 16, 512, 'Bạc', 'new', 15990000, 10, '/x.png', 'laptop')"
    )
    _, phones = execute_tool(conn, "search_products", {"brand": "ASUS"})
    _, laptops = execute_tool(conn, "search_products", {"brand": "ASUS", "category": "laptop"})
    assert phones == []
    assert [p.model for p in laptops] == ["Vivobook 15"]


def test_without_reranker_model_the_keyword_reranker_is_used(monkeypatch):
    def must_not_call(*args, **kwargs):
        raise AssertionError("reranker model called without configuration")

    monkeypatch.setattr(rag_model_reranker.httpx, "post", must_not_call)
    assert select_chunks(lambda q: [GLASS, BATTERY], "pin")[0].content == BATTERY.content
