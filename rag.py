import chromadb
from chromadb.utils import embedding_functions

from config import CHROMA_DIR, COLLECTION_NAME, EMBED_MODEL, MIN_RELEVANCE

_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL)
_client = chromadb.PersistentClient(path=CHROMA_DIR)
_col = _client.get_or_create_collection(
    COLLECTION_NAME, embedding_function=_ef, metadata={"hnsw:space": "cosine"}
)


def search(query: str, k: int = 4):
    if _col.count() == 0:
        return []
    res = _col.query(query_texts=[query], n_results=min(k, _col.count()))
    hits = []
    for doc, meta, dist in zip(
        res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        score = round(1 - dist, 3)
        if score >= MIN_RELEVANCE:
            hits.append({"source": meta["source"], "score": score, "text": doc})
    return hits

def count() -> int:
    return _col.count()