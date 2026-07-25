import os, json, hmac, hashlib, requests
from dotenv import load_dotenv

load_dotenv()
secret = os.getenv("GITHUB_WEBHOOK_SECRET", "").encode("utf-8")

payload = {
    "action": "opened",
    "pull_request": {
        "id": 12345,
        "number": 16,
        "title": "Test PR for fallback models",
        "body": "Test body",
        "state": "open",
        "user": {
            "login": "anuj11122005",
            "id": 136329954,
            "avatar_url": "https://avatars.githubusercontent.com/u/136329954?v=4"
        },
        "head": {
            "ref": "fix/multi-provider-fallback",
            "sha": "a2cdd2b",
            "label": "anuj11122005:fix/multi-provider-fallback"
        },
        "base": {
            "ref": "main",
            "sha": "17521db",
            "label": "anuj11122005:main"
        },
        "created_at": "2026-07-25T08:00:00Z",
        "updated_at": "2026-07-25T08:00:00Z"
    },
    "repository": {
        "id": 1297240427,
        "name": "reviewops-ai",
        "full_name": "anuj11122005/reviewops-ai",
        "html_url": "https://github.com/anuj11122005/reviewops-ai",
        "owner": {
            "login": "anuj11122005",
            "id": 136329954,
            "avatar_url": "https://avatars.githubusercontent.com/u/136329954?v=4"
        }
    }
}

payload_bytes = json.dumps(payload).encode("utf-8")
signature = hmac.new(secret, payload_bytes, hashlib.sha256).hexdigest()

headers = {
    "Content-Type": "application/json",
    "X-Hub-Signature-256": f"sha256={signature}",
    "X-GitHub-Event": "pull_request"
}

r = requests.post("http://localhost:8000/api/webhooks/github", data=payload_bytes, headers=headers)
print("Status:", r.status_code)
print("Response:", r.text)
