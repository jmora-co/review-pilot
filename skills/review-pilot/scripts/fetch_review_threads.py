#!/usr/bin/env python3
"""Fetch GitHub pull-request review threads through the gh CLI.

Full conversations belong on disk. Stdout is either a metadata index, a single
thread, or (compat) the full snapshot.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from typing import Any


QUERY = r"""
query ReviewThreads($owner: String!, $name: String!, $number: Int!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequest(number: $number) {
      id
      number
      url
      headRefName
      headRefOid
      reviewThreads(first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          isResolved
          isOutdated
          path
          line
          originalLine
          startLine
          originalStartLine
          comments(first: 100) {
            pageInfo { hasNextPage endCursor }
            nodes {
              id
              databaseId
              author { login }
              body
              url
              createdAt
              updatedAt
            }
          }
        }
      }
    }
  }
}
"""

COMMENTS_QUERY = r"""
query ReviewThreadComments($threadId: ID!, $cursor: String!) {
  node(id: $threadId) {
    ... on PullRequestReviewThread {
      comments(first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          databaseId
          author { login }
          body
          url
          createdAt
          updatedAt
        }
      }
    }
  }
}
"""


def run_gh(*args: str) -> str:
    result = subprocess.run(
        ["gh", *args], check=False, text=True, capture_output=True
    )
    if result.returncode:
        message = result.stderr.strip() or result.stdout.strip() or "gh command failed"
        raise RuntimeError(message)
    return result.stdout


def infer_repo() -> str:
    return run_gh("repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner").strip()


def graphql(owner: str, name: str, number: int, cursor: str | None) -> dict[str, Any]:
    args = [
        "api",
        "graphql",
        "-f",
        f"query={QUERY}",
        "-F",
        f"owner={owner}",
        "-F",
        f"name={name}",
        "-F",
        f"number={number}",
    ]
    if cursor:
        args.extend(["-F", f"cursor={cursor}"])
    return json.loads(run_gh(*args))


def fetch_remaining_comments(thread: dict[str, Any]) -> None:
    comments = thread["comments"]
    page_info = comments["pageInfo"]
    while page_info["hasNextPage"]:
        cursor = page_info.get("endCursor")
        if not cursor:
            raise RuntimeError("GitHub reported more comments without an end cursor")
        payload = json.loads(
            run_gh(
                "api",
                "graphql",
                "-f",
                f"query={COMMENTS_QUERY}",
                "-F",
                f"threadId={thread['id']}",
                "-F",
                f"cursor={cursor}",
            )
        )
        connection = payload.get("data", {}).get("node", {}).get("comments")
        if not connection:
            raise RuntimeError(f"could not paginate comments for thread {thread['id']}")
        comments["nodes"].extend(connection.get("nodes") or [])
        page_info = connection["pageInfo"]
    comments.pop("pageInfo", None)


def fetch(owner: str, name: str, number: int) -> dict[str, Any]:
    threads: list[dict[str, Any]] = []
    cursor: str | None = None
    pull_request: dict[str, Any] | None = None

    while True:
        payload = graphql(owner, name, number, cursor)
        pull_request = payload.get("data", {}).get("repository", {}).get("pullRequest")
        if not pull_request:
            raise RuntimeError(f"pull request {owner}/{name}#{number} was not found")

        connection = pull_request["reviewThreads"]
        page_threads = connection.get("nodes") or []
        for thread in page_threads:
            fetch_remaining_comments(thread)
        threads.extend(page_threads)
        page_info = connection["pageInfo"]
        if not page_info["hasNextPage"]:
            break
        cursor = page_info.get("endCursor")
        if not cursor:
            raise RuntimeError("GitHub reported another page without an end cursor")

    assert pull_request is not None
    return {
        "repository": f"{owner}/{name}",
        "pullRequest": {key: value for key, value in pull_request.items() if key != "reviewThreads"},
        "threads": threads,
    }


def comment_nodes(thread: dict[str, Any]) -> list[dict[str, Any]]:
    comments = thread.get("comments") or {}
    if isinstance(comments, dict):
        return list(comments.get("nodes") or [])
    if isinstance(comments, list):
        return comments
    return []


def thread_index_entry(thread: dict[str, Any]) -> dict[str, Any]:
    comments = comment_nodes(thread)
    first = comments[0] if comments else {}
    author = first.get("author") or {}
    return {
        "id": thread.get("id"),
        "isResolved": thread.get("isResolved"),
        "isOutdated": thread.get("isOutdated"),
        "path": thread.get("path"),
        "line": thread.get("line"),
        "originalLine": thread.get("originalLine"),
        "startLine": thread.get("startLine"),
        "originalStartLine": thread.get("originalStartLine"),
        "commentCount": len(comments),
        "firstCommentId": first.get("id"),
        "firstCommentDatabaseId": first.get("databaseId"),
        "firstAuthor": author.get("login") if isinstance(author, dict) else None,
        "firstBody": first.get("body") or "",
    }


def build_index(result: dict[str, Any], snapshot_path: str | None = None) -> dict[str, Any]:
    return {
        "repository": result.get("repository"),
        "pullRequest": result.get("pullRequest"),
        "snapshotPath": snapshot_path,
        "threads": [thread_index_entry(thread) for thread in result.get("threads") or []],
    }


def load_snapshot(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict) or "threads" not in payload:
        raise RuntimeError(f"{path} is not a review-thread snapshot")
    return payload


def write_snapshot(path: str, result: dict[str, Any]) -> None:
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".rp-threads-", suffix=".json", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o600)
        os.replace(tmp_path, path)
        os.chmod(path, 0o600)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def find_thread(result: dict[str, Any], thread_id: str) -> dict[str, Any]:
    for thread in result.get("threads") or []:
        if thread.get("id") == thread_id:
            return thread
    raise RuntimeError(f"thread {thread_id} was not in the snapshot")


def emit(payload: dict[str, Any]) -> None:
    json.dump(payload, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")


def filter_active(result: dict[str, Any]) -> dict[str, Any]:
    filtered = dict(result)
    filtered["threads"] = [
        thread for thread in result.get("threads") or [] if not thread.get("isResolved")
    ]
    return filtered


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr", type=int, help="pull-request number")
    parser.add_argument("--repo", help="owner/name; inferred from the current repository")
    parser.add_argument(
        "--active-only", action="store_true", help="emit unresolved threads only"
    )
    parser.add_argument(
        "--output",
        help="write the full snapshot to this path and print a metadata index to stdout",
    )
    parser.add_argument(
        "--from-snapshot",
        help="read threads from a snapshot file instead of calling GitHub",
    )
    parser.add_argument(
        "--thread",
        help="print one full thread from --from-snapshot instead of the index",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        if args.thread and not args.from_snapshot:
            raise RuntimeError("--thread requires --from-snapshot")
        if args.from_snapshot:
            result = load_snapshot(args.from_snapshot)
        else:
            if args.pr is None:
                raise RuntimeError("--pr is required unless --from-snapshot is set")
            repo = args.repo or infer_repo()
            owner, name = repo.split("/", 1)
            result = fetch(owner, name, args.pr)
        if args.active_only:
            result = filter_active(result)
        if args.from_snapshot and args.thread:
            emit(find_thread(result, args.thread))
            return 0
        if args.output:
            write_snapshot(args.output, result)
            emit(build_index(result, args.output))
            return 0
        if args.from_snapshot:
            emit(build_index(result, args.from_snapshot))
            return 0
        emit(result)
        return 0
    except (RuntimeError, ValueError, json.JSONDecodeError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
