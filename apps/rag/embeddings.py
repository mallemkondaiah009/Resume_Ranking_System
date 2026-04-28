from functools import lru_cache

from django.conf import settings


@lru_cache(maxsize=1)
def get_embeddings_model():
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL,
        encode_kwargs={"normalize_embeddings": True},
    )


def embed_query(text: str) -> list[float]:
    return get_embeddings_model().embed_query(text)


def embed_documents(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    return get_embeddings_model().embed_documents(texts)

