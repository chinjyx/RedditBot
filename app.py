#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import urllib.request
from collections import Counter
from urllib.parse import urlparse


USER_AGENT = "ReadonlyResearchTool/1.0"


def reddit_json_url(url: str) -> str:
    parsed = urlparse(url)
    if "reddit.com" not in parsed.netloc:
        raise ValueError("Expected a reddit.com URL")
    path = parsed.path.rstrip("/")
    if not path.endswith(".json"):
        path = f"{path}.json"
    return f"https://www.reddit.com{path}"


def fetch_json(url: str) -> dict | list:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def summarize_text(texts: list[str]) -> str:
    words = []
    for text in texts:
        words.extend(re.findall(r"[a-zA-Z][a-zA-Z-]{3,}", text.lower()))
    common = [
        word
        for word, _ in Counter(words).most_common(10)
        if word not in {"that", "this", "with", "from", "they", "have", "would", "there", "about"}
    ]
    if not common:
        return "No clear discussion themes found."
    return "Common discussion themes: " + ", ".join(common[:8])


def summarize_thread(url: str) -> dict:
    data = fetch_json(reddit_json_url(url))
    post = data[0]["data"]["children"][0]["data"]
    comments = []
    for child in data[1]["data"].get("children", []):
        if child.get("kind") != "t1":
            continue
        item = child.get("data", {})
        body = clean(item.get("body", ""))
        if not body or body in {"[deleted]", "[removed]"}:
            continue
        comments.append(
            {
                "score": item.get("score", 0),
                "body": body[:600],
                "permalink": "https://www.reddit.com" + item.get("permalink", ""),
            }
        )
    top_comments = sorted(comments, key=lambda item: item["score"], reverse=True)[:8]
    texts = [post.get("title", ""), post.get("selftext", "")] + [comment["body"] for comment in top_comments]
    return {
        "title": post.get("title", ""),
        "subreddit": post.get("subreddit", ""),
        "score": post.get("score", 0),
        "comments": post.get("num_comments", 0),
        "url": "https://www.reddit.com" + post.get("permalink", ""),
        "summary": summarize_text(texts),
        "top_comments": top_comments,
    }


def summarize_subreddit(subreddit: str, limit: int = 10) -> dict:
    url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit={limit}"
    data = fetch_json(url)
    posts = []
    texts = []
    for child in data.get("data", {}).get("children", []):
        post = child.get("data", {})
        title = clean(post.get("title", ""))
        selftext = clean(post.get("selftext", ""))
        texts.extend([title, selftext])
        posts.append(
            {
                "title": title,
                "score": post.get("score", 0),
                "comments": post.get("num_comments", 0),
                "url": "https://www.reddit.com" + post.get("permalink", ""),
            }
        )
    return {
        "subreddit": subreddit,
        "summary": summarize_text(texts),
        "posts": posts,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only Reddit discussion summarizer.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    thread_parser = subparsers.add_parser("thread", help="Summarize one Reddit thread URL.")
    thread_parser.add_argument("url")

    subreddit_parser = subparsers.add_parser("subreddit", help="Surface recent posts from a subreddit.")
    subreddit_parser.add_argument("subreddit")
    subreddit_parser.add_argument("--limit", type=int, default=10)

    args = parser.parse_args()
    if args.command == "thread":
        print(json.dumps(summarize_thread(args.url), indent=2, ensure_ascii=False))
    elif args.command == "subreddit":
        print(json.dumps(summarize_subreddit(args.subreddit, args.limit), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
