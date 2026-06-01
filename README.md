# Reddit Read-Only Research Tool

This is a minimal read-only Reddit research tool.

It is designed for one purpose:

- A user provides a Reddit thread URL or subreddit name.
- The tool fetches public Reddit post/comment data.
- The tool returns a short summary of the discussion and a list of surfaced comments/posts.

It does not:

- post comments
- vote
- send messages
- moderate communities
- impersonate users
- collect private data
- automate engagement

## Use Case

This tool helps a user review public Reddit discussions they are already interested in. It can summarize a specific thread or surface recent posts from a subreddit.

## Environment Variables

For official Reddit API access, configure:

```text
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
REDDIT_USER_AGENT=ReadonlyResearchTool/1.0
```

The sample code below uses Reddit's public JSON endpoints for demonstration. Production use should use Reddit OAuth/API credentials if required by Reddit.

## Run Locally

```bash
python3 app.py thread "https://www.reddit.com/r/aigamedev/comments/1tp15ps/how_would_you_define_an_ainative_game/"
```

```bash
python3 app.py subreddit aigamedev
```

