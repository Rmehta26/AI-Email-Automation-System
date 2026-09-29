import json
import urllib.request

from rag.retriever import retrieve


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:1b"


def generate_answer(question, evidence):
    """Generate a grounded answer using retrieved repository evidence."""

    evidence_text = []

    for index, item in enumerate(evidence, start=1):

        metadata = item.get("metadata", {})

        evidence_text.append(
            f"""
[E{index}]
Source type: {metadata.get("source_type", "")}
File: {metadata.get("file_path", "")}
Commit: {metadata.get("commit_sha", "")}
GitHub URL: {metadata.get("github_url", "")}

Evidence:
{item.get("text", "")}
""".strip()
        )

    context = "\n\n".join(evidence_text)

    prompt = f"""
You are the Repository History Assistant.

Project:
RAG-Based Repository History Assistant

Answer the user's question using ONLY the repository evidence provided below.

Rules:
1. Do not invent facts, motivations, commits, issues, pull requests, or causes.
2. Clearly distinguish documented evidence from inference.
3. If the evidence does not explain why something happened, explicitly say that the repository evidence does not establish the reason.
4. Mention relevant file names and commit identifiers when available.
5. Keep the answer concise and useful.
6. Cite supporting evidence using [E1], [E2], etc.

User question:
{question}

Retrieved repository evidence:
{context}

Now provide the evidence-based answer.

Required answer format:
1. Give a direct answer in 2-4 sentences.
2. Cite every factual claim using [E1], [E2], etc.
3. Do not repeat the same statement.
4. If the retrieved evidence explains what or when something changed but does not explain why, explicitly state that the reason is not documented in the retrieved evidence.
5. Never invent a motivation.""".strip()

    payload = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1
        }
    }).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urllib.request.urlopen(request) as response:
        result = json.loads(
            response.read().decode("utf-8")
        )

    return result["response"].strip()


def main():

    question = input(
        "\nEnter your repository question: "
    ).strip()

    if not question:
        print("No question provided.")
        return

    evidence = retrieve(
        question,
        top_k=5
    )

    print("\n=== EVIDENCE-BASED ANSWER ===\n")

    answer = generate_answer(
        question,
        evidence
    )

    print(answer)

    print("\n=== SUPPORTING EVIDENCE ===\n")

    for index, item in enumerate(
        evidence,
        start=1
    ):

        metadata = item.get("metadata", {})

        print(
            f"[E{index}] "
            f"{metadata.get('source_type', 'unknown')}"
        )

        if metadata.get("file_path"):
            print(
                f"File: {metadata['file_path']}"
            )

        if metadata.get("commit_sha"):
            print(
                f"Commit: {metadata['commit_sha']}"
            )

        print()


if __name__ == "__main__":
    main()
