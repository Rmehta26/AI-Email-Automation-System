import json
from pathlib import Path

from ingestion.document_generator import RepositoryDocumentGenerator
from ingestion.github_document_generator import GitHubDocumentGenerator


LOCAL_DOCUMENTS = Path("data/repository_documents.json")
GITHUB_DOCUMENTS = Path("data/github_documents.json")
COMBINED_DOCUMENTS = Path("data/all_documents.json")


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, documents):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            documents,
            file,
            indent=2,
            ensure_ascii=False
        )


def build_knowledge_base():

    print("\n=== BUILDING KNOWLEDGE BASE ===\n")

    # Generate local repository documents
    local_generator = RepositoryDocumentGenerator()

    local_documents = local_generator.generate_all()

    save_json(
        LOCAL_DOCUMENTS,
        local_documents
    )

    print(
        f"Local documents: "
        f"{len(local_documents)}"
    )

    # Generate GitHub documents
    github_generator = GitHubDocumentGenerator(
        "Rmehta26",
        "AI-Email-Automation-System"
    )

    github_documents = github_generator.generate_all()

    save_json(
        GITHUB_DOCUMENTS,
        github_documents
    )

    print(
        f"GitHub documents: "
        f"{len(github_documents)}"
    )

    # Merge both sources
    all_documents = (
        local_documents +
        github_documents
    )

    save_json(
        COMBINED_DOCUMENTS,
        all_documents
    )

    print(
        f"\nCombined documents: "
        f"{len(all_documents)}"
    )

    print(
        f"Saved to: "
        f"{COMBINED_DOCUMENTS}"
    )

    # Show document distribution
    print("\nDocument distribution:")

    source_counts = {}

    for document in all_documents:
        source_type = document["source_type"]

        source_counts[source_type] = (
            source_counts.get(source_type, 0) + 1
        )

    for source_type, count in sorted(
        source_counts.items()
    ):
        print(
            f"  {source_type}: {count}"
        )


if __name__ == "__main__":
    build_knowledge_base()
