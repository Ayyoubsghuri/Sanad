---
title: Sanad
emoji: ⚖️
colorFrom: gray
colorTo: green
sdk: docker
app_port: 7860
pinned: false
short_description: Moroccan law assistant, answers from the official texts
---

# Sanad · سند (public version)

Ask a question on Moroccan law: Sanad answers from the official texts in force on the date, cites every article, shows
similar Court of Cassation rulings and what you can do next. Information only, not legal advice.

**Privacy.** This server keeps nothing about you: each question is answered in memory and forgotten; names and
identifiers are masked before anything reaches the AI service; your conversations stay only in your own browser.

## Deploy your own copy

> Hugging Face now requires a **PRO** subscription to run Docker Spaces, even on the free CPU hardware.
> The same Dockerfile also runs on any server with Docker (for example an Oracle Cloud "Always Free" machine).

1. On huggingface.co: **New Space** → SDK **Docker** → *Blank*.
2. Upload the three files of this folder (`Dockerfile`, `start.sh`, `README.md`) to the Space.
3. In the Space's **Settings → Variables and secrets**, add:

| Name | Kind | Value |
|---|---|---|
| `LEGALRAG_LLM_PROVIDER` | variable | `openai_compat` (OpenAI, Gemini, Groq, OpenRouter…) or `anthropic` |
| `LEGALRAG_LLM_MODEL` | variable | the model name, e.g. `gemini-2.5-flash` |
| `LEGALRAG_LLM_BASE_URL` | variable | for Gemini: `https://generativelanguage.googleapis.com/v1beta/openai`; for Groq: `https://api.groq.com/openai/v1` |
| `LEGALRAG_SECRET_LLM_MAIN` | **secret** | the AI service's API key |
| `LEGALRAG_CLOUDFLARE_ACCOUNT` | variable | Cloudflare account ID (search by meaning) |
| `LEGALRAG_SECRET_CLOUDFLARE_TOKEN` | **secret** | Cloudflare API token with the Workers AI permission |
| `LEGALRAG_PUBLIC_PER_HOUR` / `LEGALRAG_PUBLIC_PER_DAY` | variable | questions per visitor (default 20 / 60) |
| `LEGALRAG_PUBLIC_API_KEYS` | **secret** | for other websites: `site-name:long-random-key,other-site:key2` |

4. The Space builds and starts; each start downloads the law pack and the rulings (a few minutes).

Keys are only in the Space's secrets, never in the code. A Space without visitors may sleep and wake on the next visit
(the first page then takes a few minutes).

## Public API for other websites

```
POST /v1/public/ask
X-Api-Key: <the key given to that website>
{"question": "ما هي مدة الإخطار في مدونة الشغل؟", "as_of": "2026-11-01"}
```

The reply holds the verified statements (`answer`), the articles they rest on (`sources`), similar rulings (`rulings`)
and the practical steps (`next_steps`). Nothing is stored. Each key has its own daily limit (`LEGALRAG_PUBLIC_API_PER_DAY`).

## What is not available here

Settings, API keys, law pack and Bulletin Officiel updates, file uploads and the Professional Toolkit are closed on the
public server: install Sanad on your computer for them (see the main repository).
