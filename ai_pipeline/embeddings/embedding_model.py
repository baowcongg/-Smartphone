"""Step 3 - Embedding: turn chunk texts into vectors. The OpenAI client is the only network dependency."""
from typing import Protocol

# The API accepts up to 2048 inputs per request; stay far below it to keep request bodies small.
DEFAULT_BATCH_SIZE = 96


class Embedder(Protocol):
    dimensions: int

    def embed(self, texts: list[str]) -> list[list[float]]:
        """One vector per input text, in the same order."""


class OpenAIEmbedder:
    def __init__(self, api_key: str, model: str, dimensions: int, batch_size: int = DEFAULT_BATCH_SIZE) -> None:
        from openai import OpenAI  # imported lazily so dry runs and tests do not need the package configured

        self._client = OpenAI(api_key=api_key, timeout=60.0, max_retries=3)  # SDK retries 429/5xx with backoff
        self._model = model
        self._batch_size = batch_size
        self.dimensions = dimensions

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for start in range(0, len(texts), self._batch_size):
            response = self._client.embeddings.create(
                model=self._model,
                input=texts[start : start + self._batch_size],
                dimensions=self.dimensions,
            )
            vectors.extend(item.embedding for item in sorted(response.data, key=lambda item: item.index))
        return vectors
