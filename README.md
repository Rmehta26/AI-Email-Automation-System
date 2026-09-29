# RAG-Based Repository History Assistant

An AI-powered developer assistant that combines repository code with
development history to provide evidence-based answers about why code
changed, what caused bugs, and how the repository evolved.

## Core Capabilities

- Repository code understanding
- Git commit and file-history analysis
- GitHub Pull Request integration
- GitHub Issue integration
- Documentation retrieval
- Retrieval-Augmented Generation (RAG)
- Evidence-based answers
- Source and commit citations
- Repository-aware question answering
- Automated knowledge-base updates

## Technology Stack

- Python
- FastAPI
- Git
- GitHub REST API
- ChromaDB
- Ollama
- React
- SQLite
- Docker
- GitHub Actions

## Project Structure

- `backend/` - API layer
- `ingestion/` - repository and GitHub ingestion
- `rag/` - retrieval and generation
- `database/` - persistence
- `frontend/` - web dashboard
- `tests/` - automated tests
- `evaluation/` - evaluation dataset and results
- `scripts/` - utility scripts
- `docs/` - project documentation
- `.github/workflows/` - GitHub Actions

## Project Objective

The system retrieves relevant code, commits, pull requests, issues,
and documentation before generating an answer. Answers are grounded
in retrieved repository evidence rather than relying only on the LLM's
general knowledge.
