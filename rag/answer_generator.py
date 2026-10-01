import json
import urllib.error
import urllib.request

from rag.retriever import retrieve


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:1b"

# Maximum time allowed for the LLM request.
LLM_TIMEOUT = 8


def build_prompt(question, evidence):
    evidence_text = []

    for index, item in enumerate(evidence, start=1):
        metadata = item.get("metadata", {})
        text = item.get("text", "")

        evidence_text.append(
            f"""
[E{index}]
Source: {metadata.get("source_type", "unknown")}
Commit: {metadata.get("commit_sha", "")}
Author: {metadata.get("author", "")}
Date: {metadata.get("date", "")}
Message: {metadata.get("message", "")}
File: {metadata.get("file_path", "")}

Evidence:
{text}
""".strip()
        )

    context = "\n\n".join(evidence_text)

    return f"""
You are a repository history assistant.

Answer the question ONLY using the evidence below.

Question:
{question}

Evidence:
{context}

Rules:
1. Answer in 2-3 concise sentences.
2. Cite factual claims using [E1], [E2], etc.
3. Do not invent motivation.
4. If the evidence does not document why a change happened, say so.
""".strip()


def build_fallback_answer(evidence):
    """
    Fast answer generated directly from retrieved evidence.
    Used when the LLM exceeds the time limit.
    """

    if not evidence:
        return "No repository evidence was retrieved."

    metadata = evidence[0].get("metadata", {})

    source = metadata.get(
        "source_type",
        "repository evidence"
    )

    commit = metadata.get(
        "commit_sha",
        ""
    )

    message = metadata.get(
        "message",
        ""
    )

    author = metadata.get(
        "author",
        ""
    )

    date = metadata.get(
        "date",
        ""
    )

    file_path = metadata.get(
        "file_path",
        ""
    )

    answer = []

    if commit:
        answer.append(
            f"The most relevant evidence is a {source} "
            f"associated with commit {commit} [E1]."
        )
    else:
        answer.append(
            f"The most relevant evidence is a {source} [E1]."
        )

    if message:
        answer.append(
            f"The recorded change was "
            f"'{message}' [E1]."
        )

    if file_path:
        answer.append(
            f"The related file is {file_path} [E1]."
        )

    if author or date:
        details = []

        if author:
            details.append(f"author {author}")

        if date:
            details.append(f"date {date}")

        answer.append(
            f"The change has {', '.join(details)} [E1]."
        )

    answer.append(
        "The retrieved evidence does not document "
        "a deeper motivation for the change."
    )

    return " ".join(answer)


def generate_answer(question, evidence):
    """
    Try the local LLM for up to 45 seconds.
    If it is too slow, immediately return a grounded
    evidence-based fallback answer.
    """

    prompt = build_prompt(
        question,
        evidence
    )

    payload = json.dumps(
        {
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 60,
                "num_ctx": 1536
            }
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            request,
            timeout=LLM_TIMEOUT
        ) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

        answer = result.get(
            "response",
            ""
        ).strip()

        if answer:
            return answer

        return build_fallback_answer(evidence)

    except (
        TimeoutError,
        urllib.error.URLError,
        ConnectionError
    ):
        print(
            "\n[INFO] LLM exceeded the 45-second limit."
        )
        print(
            "[INFO] Returning evidence-based fallback.\n"
        )

        return build_fallback_answer(evidence)

    except Exception as error:
        print(
            f"\n[INFO] LLM generation failed: {error}"
        )
        print(
            "[INFO] Returning evidence-based fallback.\n"
        )

        return build_fallback_answer(evidence)


def main():

    question = input(
        "\nEnter your repository question: "
    ).strip()

    if not question:
        print("No question provided.")
        return

    print(
        "\n=== RETRIEVING EVIDENCE ===\n"
    )

    evidence = retrieve(
        question,
        top_k=2
    )

    print(
        f"Retrieved evidence: {len(evidence)}"
    )

    print(
        "\n=== EVIDENCE-BASED ANSWER ===\n"
    )

    answer = generate_answer(
        question,
        evidence
    )

    print(answer)

    print(
        "\n=== SUPPORTING EVIDENCE ===\n"
    )

    for index, item in enumerate(
        evidence,
        start=1
    ):

        metadata = item.get(
            "metadata",
            {}
        )

        print(
            f"[E{index}] "
            f"{metadata.get('source_type', 'unknown')}"
        )

        if metadata.get("commit_sha"):
            print(
                f"Commit: "
                f"{metadata['commit_sha']}"
            )

        if metadata.get("author"):
            print(
                f"Author: "
                f"{metadata['author']}"
            )

        if metadata.get("date"):
            print(
                f"Date: "
                f"{metadata['date']}"
            )

        if metadata.get("message"):
            print(
                f"Message: "
                f"{metadata['message']}"
            )

        if metadata.get("file_path"):
            print(
                f"File: "
                f"{metadata['file_path']}"
            )

        print()


if __name__ == "__main__":
    main()
