# apstack Blog

Official engineering blog for **apstack** ([blog.apstack.org](https://blog.apstack.org/)), built with [MkDocs](https://www.mkdocs.org/) + [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) and styled to match [apstack.org](https://apstack.org/).

## Features

- **Unified apstack Header & Footer**: Frosted sea-glass navbar with `Products` and `Docs` dropdowns, instant client-side search (`/`), and the animated wave divider + harbor footer from `apstack.org`.
- **Sunlit Ocean Design System**: Shared `Inter` / `Fraunces` / `JetBrains Mono` typography, ocean palette, card elevation, and deep-sea code blocks.
- **MkDocs Material Blog**: Featured post card, 2-column grid, categories (`Manifesto & Vision`, `Architecture & Runtime`, `Surfaces & Ecosystem`), tags index, pagination, reading time, TOC, and RSS/JSON feeds.
- **GitHub Discussions Comments**: Powered by [Giscus](https://giscus.app/) (configured in `mkdocs.yml` under `extra.giscus`). Set `comments: false` in a post's frontmatter to disable comments for that post.
- **GitHub Pages Ready**: Automated build & deploy via `.github/workflows/deploy.yml` with custom domain `blog.apstack.org`.

## Local Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Preview with live reload
mkdocs serve

# Production strict build -> site/
mkdocs build --strict
```

## Deploying to GitHub Pages

1. Push this repository to `apstack/blog` (default branch `main`).
2. In GitHub, open **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
3. Under **Custom domain**, enter `blog.apstack.org` (also stored in `docs/CNAME`) and enable **Enforce HTTPS** once DNS propagates (`CNAME` record pointing `blog` → `apstack.github.io`).
4. Every push to `main` automatically runs `.github/workflows/deploy.yml` (`mkdocs build --strict`) and publishes `site/` to GitHub Pages. Pull requests to `main` also run the strict build check.

## Writing a New Post

Create a new Markdown file under `docs/posts/<slug>.md` and place its cover image at `docs/assets/images/covers/<slug>.jpg`:

```yaml
---
title: Your Post Title
date: 2026-12-02
slug: your-post-slug
authors:
  - apstack
categories:
  - Architecture & Runtime
tags:
  - apcore
cover: assets/images/covers/your-post-slug.jpg
description: A concise one-sentence summary shown on cards and social previews.
---

# Your Post Title

Opening lead paragraph.

<!-- more -->

Full article content...
```
