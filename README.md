# AI-Agent — AI Social Media Manager

A Python agent that generates Facebook posts in Roman Urdu with Google
Gemini, saves them to a local SQLite database, and — optionally —
publishes them to a Facebook Page. A Streamlit dashboard lets you
review, edit, publish and delete the generated posts.

## What it does

- **Content generation (`agent.py`)** — Uses Gemini (`gemini-3.5-flash-lite`)
  to create one original Roman Urdu Facebook post per time slot, rotating
  through the categories Love Shayari, Love, Couples Goals, Comedy, and a
  News Update built from the latest Pakistan news (Google News RSS, last
  24 hours only, with the original source and link).
- **Scheduler** — Runs every day at **09:00, 15:00 and 21:00 (Asia/Karachi)**.
  A slot is generated only once per day; re-runs are skipped.
- **Facebook auto-post (`facebook_poster.py`)** — Publishes a generated
  post to your Facebook Page through the Graph API. **Off by default.**
  Turn it on only when you are ready (see below).
- **Dashboard (`dashboard.py`)** — Streamlit app to filter posts by type,
  category and status, edit the text, change the status, delete a post,
  or publish a single post to Facebook manually.

## Project structure

```
agent.py            # Content generator + scheduler + optional auto-post
dashboard.py        # Streamlit dashboard for reviewing/publishing posts
facebook_poster.py  # Facebook Graph API publishing (no secrets inside)
requirements.txt    # Python dependencies
.env.example        # Template for the .env configuration file
posts.db            # SQLite database, created on first run (not in git)
```

Posts are stored in `posts.db` with `category`, `content`, `slot`,
`post_date`, `run_type` (`scheduled` / `test` / `legacy`), `status`
(`Review Required` / `Draft` / `Ready` / `Published` / `Failed`) and
`facebook_post_id` (filled in after a successful Facebook publish).

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create your configuration file
cp .env.example .env
```

Edit `.env` and add at least your Gemini key:

```env
GEMINI_API_KEY=your-gemini-api-key
```

`.env` is ignored by git — never commit your keys or tokens.

## Run the agent

```bash
# Start the daily scheduler (09:00, 15:00, 21:00 Asia/Karachi)
python agent.py

# Generate one post for every slot right now, saved as test posts
python agent.py --test
```

## Run the dashboard

```bash
streamlit run dashboard.py
```

Open the URL Streamlit prints (usually http://localhost:8501). The
dashboard needs `posts.db`, so run the agent at least once first
(or use `--test` to create test posts).

## Facebook posting

### Manual publish (recommended to start)

1. In `.env`, set `FACEBOOK_PAGE_ID` and `FACEBOOK_PAGE_ACCESS_TOKEN`.
   The token must belong to the Page and have permission to publish.
2. In the dashboard, open a post and click **📣 Publish to Facebook**.
   On success the post is marked **Published** and its Facebook post ID
   is stored; on failure it is marked **Failed** and the error is shown.

### Automatic publish

Only enable this when manual publishing works for you:

```env
FACEBOOK_PAGE_ID=your-page-id
FACEBOOK_PAGE_ACCESS_TOKEN=your-page-access-token
FACEBOOK_AUTO_POST=true
```

With `FACEBOOK_AUTO_POST=true`, `agent.py` publishes each generated post
right after saving it. If publishing fails, the post is marked **Failed**
and the error is logged — the scheduler keeps running. With the default
`FACEBOOK_AUTO_POST=false`, nothing is ever posted automatically.

## Troubleshooting

- `GEMINI_API_KEY .env mein missing hai.` — Create `.env` from
  `.env.example` and add a valid Gemini API key.
- `posts.db file nahi mili.` in the dashboard — Run `python agent.py
  --test` once to generate posts and create the database.
- Facebook post fails — Check that the Page ID is the numeric Page ID
  (not your profile), the Page Access Token is current and has publish
  permission, and that the token belongs to that Page.
- `Fresh news nahi mili.` — The news slot is skipped when no fresh
  Pakistan news is found in the RSS feed; the other slots are unaffected.
