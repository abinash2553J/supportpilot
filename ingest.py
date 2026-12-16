import pathlib

import chromadb
from chromadb.utils import embedding_functions

from config import CHROMA_DIR, COLLECTION_NAME, DOCS_DIR, EMBED_MODEL


def chunk(text: str, size: int = 800, overlap: int = 100):
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, cur = [], ""
    for p in paras:
        if len(cur) + len(p) > size and cur:
            chunks.append(cur)
            cur = cur[-overlap:] + "\n\n" + p
        else:
            cur = f"{cur}\n\n{p}" if cur else p
    if cur:
        chunks.append(cur)
    return chunks


def main():
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL)
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    col = client.create_collection(
        COLLECTION_NAME, embedding_function=ef, metadata={"hnsw:space": "cosine"}
    )

    ids, docs, metas = [], [], []
    for f in sorted(pathlib.Path(DOCS_DIR).glob("**/*.md")):
        for i, c in enumerate(chunk(f.read_text(encoding="utf-8"))):
            ids.append(f"{f.stem}-{i}")
            docs.append(c)
            metas.append({"source": f.name})

    if not docs:
        print(f"No .md files found in {DOCS_DIR}/")
        return

    col.add(ids=ids, documents=docs, metadatas=metas)
    print(f"Indexed {len(docs)} chunks from {len(set(m['source'] for m in metas))} files")


if __name__ == "__main__":
    main()