"""RAG in POST /api/chat: retrieved chunks reach the prompt and come back as sources; failures degrade quietly."""
import pytest
from fastapi.testclient import TestClient

from app.api.v1.chat import get_chat_client, get_retriever, rate_limiter
from app.db.session import get_conn
from app.main import app
from app.services.rag_reranker import rerank
from app.services.rag_retriever import RetrievedChunk
from tests.conftest import build_fixture_conn
from tests.test_chat_api import StubClient, text_reply

IPHONE_15 = RetrievedChunk("products-apple.md", 0, "iPhone 15 128GB màu xanh, bảo hành 12 tháng.", 0.62)
IPHONE_15_PRO = RetrievedChunk("products-apple.md", 1, "iPhone 15 Pro Titan đen.", 0.66)
SAMSUNG = RetrievedChunk("products-samsung.md", 0, "Galaxy S24 256GB màu đen.", 0.41)


@pytest.fixture
def conn():
    connection = build_fixture_conn()
    yield connection
    connection.close()


@pytest.fixture
def make_client(conn):
    def build(stub, retriever):
        def override_conn():
            yield conn

        app.dependency_overrides[get_conn] = override_conn
        app.dependency_overrides[get_chat_client] = lambda: stub
        app.dependency_overrides[get_retriever] = lambda: retriever
        return TestClient(app)

    yield build
    app.dependency_overrides.clear()
    rate_limiter._hits.clear()


def ask(client, message="iphone 15 bảo hành bao lâu"):
    return client.post("/api/chat", json={"message": message, "session_id": "session-rag-1"})


def test_chunks_go_into_system_prompt_and_come_back_as_sources(make_client):
    stub = StubClient([text_reply("Bảo hành 12 tháng.")])
    body = ask(make_client(stub, lambda q: [IPHONE_15, SAMSUNG])).json()

    system = stub.calls[0]["config"].system_instruction
    assert "TÀI LIỆU THAM KHẢO" in system and "bảo hành 12 tháng" in system and "products-apple.md" in system
    assert [s["source"] for s in body["sources"]] == ["products-apple.md", "products-samsung.md"]
    assert body["sources"][0]["excerpt"].startswith("iPhone 15 128GB")


def test_question_is_passed_to_the_retriever(make_client):
    seen: list[str] = []

    def retriever(question):
        seen.append(question)
        return []

    ask(make_client(StubClient([text_reply("ok")]), retriever), "ip15 giá")
    assert seen == ["ip15 giá"]


def test_without_retriever_chat_works_and_has_no_sources(make_client):
    stub = StubClient([text_reply("ok")])
    body = ask(make_client(stub, None)).json()
    assert body["sources"] == [] and "đã truy xuất theo câu hỏi" not in stub.calls[0]["config"].system_instruction


def test_retrieval_failure_degrades_to_plain_answer(make_client):
    def broken(question):
        raise ConnectionError("pgvector down")

    res = ask(make_client(StubClient([text_reply("vẫn trả lời")]), broken))
    assert res.status_code == 200 and res.json()["reply"] == "vẫn trả lời" and res.json()["sources"] == []


def test_one_source_per_document_even_with_many_chunks(make_client):
    body = ask(make_client(StubClient([text_reply("ok")]), lambda q: [IPHONE_15, IPHONE_15_PRO])).json()
    assert [s["source"] for s in body["sources"]] == ["products-apple.md"]


def test_rerank_prefers_the_chunk_matching_the_question_words():
    # Vector search alone ranks the Pro chunk first; the literal words "iphone 15 128gb" favour the other.
    ranked = rerank("iphone 15 128gb", [IPHONE_15_PRO, IPHONE_15], top_n=2)
    assert ranked[0].content == IPHONE_15.content


def test_rerank_trims_to_top_n():
    assert len(rerank("iphone", [IPHONE_15, IPHONE_15_PRO, SAMSUNG], top_n=1)) == 1
