import requests
import os
import json
import hmac
import hashlib
from datetime import datetime, timezone

EMAIL_SECRET = os.environ.get("EMAIL_SECRET", "")
NAME_SECRET = os.environ.get("NAME_SECRET", "")
RESUME_URL_SECRET = os.environ.get("RESUME_URL_SECRET", "")
SIGNING_SECRET = os.environ.get("SIGNING_SECRET", "")

GITHUB_SERVER_URL = os.environ.get("GITHUB_SERVER_URL", "")
GITHUB_REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "")
GITHUB_RUN_ID = os.environ.get("GITHUB_RUN_ID", "")

REPOSITORY_URL = f"{GITHUB_SERVER_URL}/{GITHUB_REPOSITORY}"
ACTIONS_URL = f"{GITHUB_SERVER_URL}/{GITHUB_REPOSITORY}/actions/runs/{GITHUB_RUN_ID}"


class ApplicationSubmiter:
    def __init__(self, repository_url="", actions_link=""):
        self.email = EMAIL_SECRET
        self.name = NAME_SECRET
        self.resume_url = RESUME_URL_SECRET
        self.repo_url = repository_url
        self.actions_link = actions_link
        self.target = "https://b12.io/apply/submission"

    def build_body(self):
        timestamp = (
            datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.")
            + f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z"
        )

        data = {
            "action_run_link": self.actions_link,
            "email": self.email,
            "name": self.name,
            "repository_link": self.repo_url,
            "resume_link": self.resume_url,
            "timestamp": timestamp,
        }

        return json.dumps(data, separators=(",", ":"), sort_keys=True).encode("utf-8")

    def submit(self):
        body = self.build_body()

        signature = hmac.new(
            SIGNING_SECRET.encode("utf-8"), body, hashlib.sha256
        ).hexdigest()

        headers = {
            "Content-Type": "application/json",
            "X-Signature-256": f"sha256={signature}",
        }
        response = requests.post(self.target, data=body, headers=headers)
        response.raise_for_status()

        receipt = response.json().get("receipt")
        print(f"Submission receipt: {receipt}")


if __name__ == "__main__":
    if not EMAIL_SECRET or not NAME_SECRET or not RESUME_URL_SECRET:
        print(
            "Missing secrets. Please set EMAIL_SECRET, NAME_SECRET, and RESUME_URL_SECRET."
        )
        exit(1)

    submitter = ApplicationSubmiter(
        repository_url=REPOSITORY_URL, actions_link=ACTIONS_URL
    )
    submitter.submit()
