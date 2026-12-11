from chunker import create_chunks
from chunker_embeddings import (
    embed_chunks,
    create_embedding
)

from chunker_chroma_store import (
    add_chunks,
    search as chroma_search
)

from chunker_retriever import keyword_score
from chunker_reranker import rerank


def build_rag(
    text,
    source
):

    chunks = create_chunks(
        text,
        source=source,
        chunk_size=200,
        overlap=50
    )

    embedded_chunks = embed_chunks(
        chunks
    )

    add_chunks(
        embedded_chunks
    )

    return embedded_chunks


def retrieve(
    query,
    top_k=5
):

    query_embedding = create_embedding(
        query
    )

    semantic_results = chroma_search(
        query_embedding,
        top_k=top_k
    )

    candidates = []

    documents = (
        semantic_results["documents"][0]
    )

    metadatas = (
        semantic_results["metadatas"][0]
    )

    distances = (
        semantic_results["distances"][0]
    )

    for i in range(len(documents)):

        text = documents[i]

        metadata = metadatas[i]

        distance = distances[i]

        # Previous version, for the default squared L2 distance:
        # semantic = 1 / (
        #     1 + distance
        # )
        # it converts to a semantic score. smaller distances gives higher scores
        # if distance is 0 (very close in vector space), the semantic score will be 1,
        # which means the chunk matches the query exactly.
        # Problem: it squeezes scores together (cosine 0.9 -> 0.83, cosine 0.3 -> 0.42),
        # and with unnormalized embeddings (distance 40+) every score is close to 0,
        # so the keyword score ends up deciding the ranking.

        # The collection now uses cosine distance (see chunker_chroma_store.py),
        # where distance = 1 - cosine_similarity. So 1 - distance gives back the
        # cosine similarity: 1 = same meaning, 0 = unrelated.
        # Example: distance 0.1 -> semantic 0.9 (strong match),
        #          distance 0.7 -> semantic 0.3 (weak match).
        # This keeps the semantic score on a scale comparable to the 0-1
        # keyword score, so the 0.7 / 0.3 weights below mean what they say.
        semantic = 1 - distance

        keyword = keyword_score(
            query,
            text
        )

        combined = (
            0.7 * semantic
            +
            0.3 * keyword
        )

        candidates.append({
            "text": text,
            "source": metadata["source"],
            "chunk_id": metadata["chunk_id"],
            "semantic_score": semantic,
            "keyword_score": keyword,
            "combined_score": combined
        })

    candidates.sort(
        key=lambda item:
        item["combined_score"],
        reverse=True
    )

    candidates = candidates[:top_k]
    print(                "\nRetrieved Sources Candidates:"
            )
    
    for candidate in candidates:
    
        print(
                    f"- "
                    f"{candidate['source']} "
                    f"(chunk "
                    f"{candidate['chunk_id']})"
                )
    
    return rerank(
        query,
        candidates,
        top_k=3
    )