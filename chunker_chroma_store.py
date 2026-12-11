import chromadb
from pathlib import Path

CHROMA_DB_PATH = Path(__file__).parent / "chromadb"


client = chromadb.PersistentClient(
    path=CHROMA_DB_PATH
)


# Previous version: no distance setting, so Chroma used its default,
# squared L2 (Euclidean) distance. L2 depends on vector length as well as
# direction, and its range depends on the embedding model (0-4 for
# normalized vectors, much larger for unnormalized ones). That made the
# semantic score hard to combine with the 0-1 keyword score.
#
# collection = (
#     client.get_or_create_collection(
#         name="documents"
#     )
# )

# Use cosine distance instead: distance = 1 - cosine_similarity.
# Cosine only compares direction (meaning), not vector length, so
# 1 - distance gives back the cosine similarity on a stable scale,
# the same measure semantic_search in chunker_retriever.py uses.
#
# NOTE: the distance setting is fixed when a collection is first created.
# If a "documents" collection already exists with L2, this metadata is
# ignored: delete the chromadb/ folder and rebuild.
collection = (
    client.get_or_create_collection(
        name="documents",
        metadata={"hnsw:space": "cosine"}
    )
)


def add_chunks(chunks):

    # an empty document gives no chunks, and Chroma rejects upsert with empty lists
    if not chunks:
        return

    documents = []
    embeddings = []
    ids = []
    metadatas = []

    for chunk in chunks:

        documents.append(
            chunk["text"]
        )

        embeddings.append(
            chunk["embedding"]
        )

        ids.append(
            f'{chunk["source"]}_'
            f'{chunk["chunk_id"]}'
        )

        metadatas.append({
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"]
        })

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )


def search(
    query_embedding,
    top_k=5
):

    return collection.query(
        query_embeddings=[
            query_embedding
        ],
        n_results=top_k
    )