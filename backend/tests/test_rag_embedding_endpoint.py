"""Query embedding against OpenAI vs. a custom (vLLM) endpoint: base_url, key and `dimensions` handling."""
from types import SimpleNamespace

import openai
import pytest

from app.services import rag_retriever


class FakeOpenAI:
    instances: list["FakeOpenAI"] = []

    def __init__(self, **kwargs):
        self.init = kwargs
        self.requests: list[dict] = []
        self.embeddings = SimpleNamespace(create=self._create)
        FakeOpenAI.instances.append(self)

    def _create(self, **kwargs):
        self.requests.append(kwargs)
        return SimpleNamespace(data=[SimpleNamespace(embedding=[0.1, 0.2])])


@pytest.fixture(autouse=True)
def fake_openai(monkeypatch):
    FakeOpenAI.instances.clear()
    monkeypatch.setattr(openai, "OpenAI", FakeOpenAI)
    for name in ("OPENAI_API_KEY", "EMBEDDING_BASE_URL", "EMBEDDING_MODEL", "EMBEDDING_DIMENSIONS"):
        monkeypatch.delenv(name, raising=False)


def test_openai_sends_dimensions_and_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    assert rag_retriever._embed_query("q") == [0.1, 0.2]
    client = FakeOpenAI.instances[0]
    assert client.init["base_url"] is None and client.init["api_key"] == "sk-test"
    assert client.requests[0]["dimensions"] == 1536


def test_custom_endpoint_needs_no_key_and_omits_dimensions(monkeypatch):
    monkeypatch.setenv("EMBEDDING_BASE_URL", "https://vllm.example/embed/v1/")
    monkeypatch.setenv("EMBEDDING_MODEL", "Qwen/Qwen3-Embedding-0.6B")
    rag_retriever._embed_query("q")
    client = FakeOpenAI.instances[0]
    assert client.init["base_url"] == "https://vllm.example/embed/v1"
    assert client.init["api_key"] == "EMPTY"
    assert client.requests[0] == {"model": "Qwen/Qwen3-Embedding-0.6B", "input": ["q"]}


def test_retriever_enabled_by_either_key_or_base_url(monkeypatch):
    assert rag_retriever.build_retriever() is None
    monkeypatch.setenv("EMBEDDING_BASE_URL", "https://vllm.example/embed/v1")
    assert rag_retriever.build_retriever() is not None
