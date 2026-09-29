from fastapi import FastAPI
from pydantic import BaseModel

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
    return {
        "project": "RAG-Based Repository History Assistant",
        "status": "running"
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy"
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
