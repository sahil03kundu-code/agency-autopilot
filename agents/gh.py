"""Tiny GitHub REST helper for Actions (uses the free built-in GITHUB_TOKEN)."""
import os

from common import http

API = "https://api.github.com/repos/" + os.environ.get("GITHUB_REPOSITORY", "OWNER/REPO")


def call(method, path, data=None):
    return http(method, API + path, data, {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                                           "Accept": "application/vnd.github+json"})


def issues(label, state="open"):
    return [i for i in call("GET", f"/issues?labels={label}&state={state}&per_page=100") if "pull_request" not in i]


def comment(number, body):
    return call("POST", f"/issues/{number}/comments", {"body": body})
