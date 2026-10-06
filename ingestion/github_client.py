import base64
import json
import urllib.parse
import urllib.request


class GitHubClient:
    """Read public repository information from GitHub."""

    API_BASE = "https://api.github.com"

    def __init__(self, owner, repo):
        self.owner = owner
        self.repo = repo

    def request(self, endpoint, params=None):
        """Make a GET request to the GitHub REST API."""

        url = f"{self.API_BASE}{endpoint}"

        if params:
            url += "?" + urllib.parse.urlencode(params)

        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2026-03-10",
                "User-Agent": "repository-history-assistant",
            },
        )

        with urllib.request.urlopen(request) as response:
            return json.loads(
                response.read().decode("utf-8")
            )

    def repository(self):
        """Get repository metadata."""

        return self.request(
            f"/repos/{self.owner}/{self.repo}"
        )

    def commits(self, limit=30):
        """Get recent repository commits."""

        return self.request(
            f"/repos/{self.owner}/{self.repo}/commits",
            {
                "per_page": limit
            },
        )

    def commit(self, sha):
        """Get details for one commit."""

        return self.request(
            f"/repos/{self.owner}/{self.repo}/commits/{sha}"
        )

    def pull_requests(self, state="all", limit=30):
        """Get repository pull requests."""

        return self.request(
            f"/repos/{self.owner}/{self.repo}/pulls",
            {
                "state": state,
                "per_page": limit,
            },
        )

    def issues(self, state="all", limit=30):
        """Get repository issues."""

        return self.request(
            f"/repos/{self.owner}/{self.repo}/issues",
            {
                "state": state,
                "per_page": limit,
            },
        )

    def contents(self, path=""):
        """Get repository files or directory contents."""

        encoded_path = urllib.parse.quote(
            path,
            safe="/"
        )

        result = self.request(
            f"/repos/{self.owner}/{self.repo}/contents/{encoded_path}"
        )

        # GitHub returns Base64-encoded content for files.
        # Decode it so the ingestion pipeline can store
        # the actual README/code/documentation text.
        if (
            isinstance(result, dict)
            and result.get("type") == "file"
        ):
            content = result.get("content", "")

            if content:
                result["decoded_content"] = base64.b64decode(
                    content
                ).decode(
                    "utf-8",
                    errors="replace"
                )

        return result


def main():

    client = GitHubClient(
        "Rmehta26",
        "AI-Email-Automation-System"
    )

    print(
        "\n=== GITHUB REPOSITORY INTELLIGENCE ===\n"
    )

    repository = client.repository()

    print("Repository:")
    print(repository["full_name"])

    print("\nDescription:")
    print(repository.get("description"))

    print("\nDefault branch:")
    print(repository["default_branch"])

    print("\nVisibility:")
    print(repository["visibility"])

    commits = client.commits()

    print(
        f"\nCommits returned: {len(commits)}"
    )

    for commit in commits:
        print(
            f"  {commit['sha'][:8]} | "
            f"{commit['commit']['author']['name']} | "
            f"{commit['commit']['message'].splitlines()[0]}"
        )

    pull_requests = client.pull_requests()

    print(
        f"\nPull requests returned: "
        f"{len(pull_requests)}"
    )

    issues = client.issues()

    real_issues = [
        issue
        for issue in issues
        if "pull_request" not in issue
    ]

    print(
        f"Issues returned: "
        f"{len(real_issues)}"
    )

    files = client.contents()

    print("\nRepository root:")

    for item in files:
        print(
            f"  - {item['type']}: "
            f"{item['name']}"
        )


if __name__ == "__main__":
    main()
