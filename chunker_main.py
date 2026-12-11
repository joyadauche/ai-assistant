from pathlib import Path

from chunker_advanced_rag import (
    build_rag,
    retrieve
)

from chunker_generator import (
    generate_answer
)


DOCUMENT_PATH = (
     Path(__file__).parent / "chunker_docs" / "python.txt"
)


def main():

    text = DOCUMENT_PATH.read_text(
        encoding="utf-8"
    )

    print("Building RAG knowledge base...")

    build_rag(
        text,
        DOCUMENT_PATH.name
    )

    print(
        "\nAdvanced RAG is ready."
    )

    while True:

        query = input(
            "\nYou : "
        ).strip()

        # skip empty input: the embedding API rejects empty text
        if not query:
            continue

        if query.lower() in {
            "exit",
            "quit"
        }:
            break

        # retrieve() and generate_answer() make up to 7 API calls per question
        # (1 embedding + 5 reranks + 1 answer). Without this try, one timeout,
        # rate limit or dropped connection would crash the whole session.
        try:
            results = retrieve(
                query,
                top_k=5
            )

            print(
                "\nRetrieved Sources Ranking:"
            )

            for result in results:

                print(
                    f"- "
                    f"{result['source']} "
                    f"(chunk "
                    f"{result['chunk_id']})"
                )

            answer = generate_answer(
                query,
                results
            )
        except Exception as e:
            print(f"\nSomething went wrong: {e}. Try again.")
            continue

        print(
            "\nRAG :"
        )

        print(answer)


if __name__ == "__main__":
    main()

