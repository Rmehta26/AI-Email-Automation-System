import json

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

from pathlib import Path
import subprocess

from rag.answer_generator import generate_answer
from rag.retriever import retrieve

app = FastAPI(
    title="RAG-Based Repository History Assistant",
    description=(
        "Evidence-driven AI system for understanding "
        "code and development history."
    ),
    version="1.0.0"
)


class QueryRequest(BaseModel):
    question: str

@app.get("/")
def root():
    return FileResponse("frontend/index.html")

@app.get("/api/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/api/history")
def repository_history():
    """Return recent commits from the current repository."""
    project_root = Path(__file__).resolve().parent.parent

    result = subprocess.run(
        [
            "git",
            "-C",
            str(project_root),
            "log",
            "-8",
            "--date=iso-strict",
            "--pretty=format:%H%x1f%h%x1f%an%x1f%aI%x1f%s%x1e",
        ],
        capture_output=True,
        text=True,
        check=True,
    )

    commits = []

    for record in result.stdout.split("\x1e"):
        record = record.strip()

        if not record:
            continue

        parts = record.split("\x1f")

        if len(parts) != 5:
            continue

        sha, short_sha, author, date, message = parts

        commits.append(
            {
                "sha": sha,
                "short_sha": short_sha,
                "author": author,
                "date": date,
                "message": message,
            }
        )

    return {
        "repository": project_root.name,
        "branch": subprocess.run(
            [
                "git",
                "-C",
                str(project_root),
                "branch",
                "--show-current",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip(),
        "commits": commits,
    }



@app.get("/api/evaluation")
def evaluation_metrics():
    """Return stored mid-term evaluation results."""

    def load_json(path):
        file_path = Path(path)

        if not file_path.exists():
            return None

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:
            return json.load(file)

    rag = load_json(
        "evaluation/metrics.json"
    )

    baseline = load_json(
        "evaluation/baseline_metrics.json"
    )

    comparison = load_json(
        "evaluation/graphs/comparison_values.json"
    )

    return {
        "baseline": baseline,
        "rag": rag,
        "comparison": comparison
    }


@app.post("/api/query")
def query_repository(request: QueryRequest):

    question = request.question.strip()

    if not question:
        return {
            "answer": "Please provide a repository question.",
            "evidence": []
        }

    evidence = retrieve(
        question,
        top_k=5
    )

    answer = generate_answer(
        question,
        evidence
    )

    evidence_response = []

    for index, item in enumerate(
        evidence,
        start=1
    ):

        metadata = item.get(
            "metadata",
            {}
        )

        evidence_response.append({
            "id": f"E{index}",
            "source_type": metadata.get(
                "source_type"
            ),
            "repository": metadata.get(
                "repository"
            ),
            "file_path": metadata.get(
                "file_path"
            ),
            "commit_sha": metadata.get(
                "commit_sha"
            ),
            "author": metadata.get(
                "author"
            ),
            "date": metadata.get(
                "date"
            ),
            "message": metadata.get(
                "message"
            ),
            "github_url": metadata.get(
                "github_url"
            ),
            "distance": item.get(
                "distance"
            ),
            "text": item.get(
                "text"
            )
        })

    return {
        "question": question,
        "answer": answer,
        "evidence": evidence_response
    }
