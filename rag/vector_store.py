import json
from pathlib import Path

import chromadb


EMBEDDED_FILE = Path("data/embedded_chunks.json")
CHROMA_PATH = "data/chroma"
COLLECTION_NAME = "repository_history"


def build_vector_store():

    print("\n=== BUILDING VECTOR STORE ===\n")

    with open(
        EMBEDDED_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        chunks = json.load(file)

    client = chromadb.PersistentClient(
        path=CHROMA_PATH
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "description": (
                "Repository code and development "
                "history knowledge base"
            )
        }
    )

    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for chunk in chunks:

        ids.append(
            chunk["chunk_id"]
        )

        documents.append(
            chunk["text"]
        )

        embeddings.append(
            chunk["embedding"]
        )

        metadatas.append({
            "source_type": (
                chunk.get("source_type")
                or "unknown"
            ),
            "repository": (
                chunk.get("repository")
                or ""
            ),
            "file_path": (
                chunk.get("file_path")
                or ""
            ),
            "commit_sha": (
                chunk.get("commit_sha")
                or ""
            ),
            "github_url": (
                chunk.get("github_url")
                or ""
            )
        })

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(
        f"Chunks loaded: {len(chunks)}"
    )

    print(
        f"Collection: {COLLECTION_NAME}"
    )

    print(
        f"Stored vectors: "
        f"{collection.count()}"
    )

    print(
        f"Database path: {CHROMA_PATH}"
    )


if __name__ == "__main__":
    build_vector_store()
