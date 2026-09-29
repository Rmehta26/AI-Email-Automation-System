from ingestion.github_client import GitHubClient


class GitHubDocumentGenerator:
    """Generate structured documents from a GitHub repository."""

    def __init__(self, owner, repo):
        self.client = GitHubClient(owner, repo)

    def generate_repository_document(self):
        repository = self.client.repository()

        return {
            "source_type": "github_repository",
            "repository": repository["full_name"],
            "content": {
                "name": repository["name"],
                "description": repository.get("description"),
                "default_branch": repository.get("default_branch"),
                "visibility": repository.get("visibility"),
                "language": repository.get("language"),
                "html_url": repository.get("html_url")
            }
        }

    def generate_commit_documents(self):
        documents = []

        commits = self.client.commits()

        for commit in commits:
            sha = commit["sha"]

            details = self.client.commit(sha)

            documents.append({
                "source_type": "github_commit",
                "repository": details["html_url"].split("/commit/")[0],
                "commit_sha": sha,
                "author": (
                    details["commit"]
                    .get("author", {})
                    .get("name")
                ),
                "date": (
                    details["commit"]
                    .get("author", {})
                    .get("date")
                ),
                "message": (
                    details["commit"]
                    .get("message")
                ),
                "github_url": details.get("html_url"),
                "content": {
                    "changed_files": [
                        file["filename"]
                        for file in details.get("files", [])
                    ],
                    "additions": details.get("stats", {}).get(
                        "additions", 0
                    ),
                    "deletions": details.get("stats", {}).get(
                        "deletions", 0
                    )
                }
            })

        return documents

    def generate_file_documents(self):
        documents = []

        items = self.client.contents()

        for item in items:
            if item["type"] != "file":
                continue

            documents.append({
                "source_type": "github_file",
                "repository": f"{self.client.owner}/{self.client.repo}",
                "file_path": item["path"],
                "github_url": item["html_url"],
                "content": {
                    "name": item["name"],
                    "path": item["path"],
                    "size": item.get("size", 0),
                    "download_url": item.get("download_url")
                }
            })

        return documents

    def generate_issue_documents(self):
        documents = []

        issues = self.client.issues()

        for issue in issues:

            if "pull_request" in issue:
                continue

            documents.append({
                "source_type": "github_issue",
                "repository": f"{self.client.owner}/{self.client.repo}",
                "issue_number": issue["number"],
                "title": issue["title"],
                "state": issue["state"],
                "author": issue["user"]["login"],
                "github_url": issue["html_url"],
                "content": {
                    "title": issue["title"],
                    "body": issue.get("body"),
                    "state": issue["state"]
                }
            })

        return documents

    def generate_pull_request_documents(self):
        documents = []

        pull_requests = self.client.pull_requests()

        for pr in pull_requests:

            documents.append({
                "source_type": "github_pull_request",
                "repository": f"{self.client.owner}/{self.client.repo}",
                "pr_number": pr["number"],
                "title": pr["title"],
                "state": pr["state"],
                "author": pr["user"]["login"],
                "github_url": pr["html_url"],
                "content": {
                    "title": pr["title"],
                    "body": pr.get("body"),
                    "state": pr["state"],
                    "base_branch": pr["base"]["ref"],
                    "head_branch": pr["head"]["ref"]
                }
            })

        return documents

    def generate_all(self):
        documents = []

        documents.append(
            self.generate_repository_document()
        )

        documents.extend(
            self.generate_commit_documents()
        )

        documents.extend(
            self.generate_file_documents()
        )

        documents.extend(
            self.generate_issue_documents()
        )

        documents.extend(
            self.generate_pull_request_documents()
        )

        return documents


def main():

    generator = GitHubDocumentGenerator(
        "Rmehta26",
        "AI-Email-Automation-System"
    )

    documents = generator.generate_all()

    print("\n=== GITHUB DOCUMENT GENERATION ===\n")

    print(
        f"Total GitHub documents: "
        f"{len(documents)}"
    )

    for document in documents:
        print(
            f"- {document['source_type']}"
        )


if __name__ == "__main__":
    main()
