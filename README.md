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

# English only, with live reload -> http://127.0.0.1:8000/
mkdocs serve

# Chinese only, with live reload -> http://127.0.0.1:8000/
mkdocs serve -f mkdocs.zh.yml

# Production strict builds (English first, then Chinese -> site/ and site/zh/)
mkdocs build --strict
mkdocs build -f mkdocs.zh.yml --strict

# Preview the real two-language site (the language switcher uses /zh/ paths)
python3 -m http.server -d site 8000
```

The build order matters: the English build cleans `site/`, so it must run before the
Chinese build. `mkdocs serve` only knows about one build at a time, which is why the
last command above is the honest way to check the switcher and `/zh/` output.

## Deploying to GitHub Pages

1. Push this repository to `apstack/blog` (default branch `main`).
2. In GitHub, open **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
3. Under **Custom domain**, enter `blog.apstack.org` (also stored in `docs/CNAME`) and enable **Enforce HTTPS** once DNS propagates (`CNAME` record pointing `blog` → `apstack.github.io`).
4. Every push to `main` automatically runs `.github/workflows/deploy.yml` (`mkdocs build --strict`, then `mkdocs build -f mkdocs.zh.yml --strict`) and publishes `site/` (which contains `/zh/`) to GitHub Pages. Pull requests to `main` run the same two strict builds.

## Multi-language Layout

The site is built once per language from sibling doc trees. English stays at `/` with
unchanged URLs; Chinese is published at `/zh/`:

| Locale | Docs | Config | Output | URL |
| --- | --- | --- | --- | --- |
| English | `docs/` | `mkdocs.yml` | `site/` | `/` |
| Chinese | `docs-zh/` | `mkdocs.zh.yml` | `site/zh/` | `/zh/` |

`mkdocs.zh.yml` inherits `mkdocs.yml` (`INHERIT`), overrides `docs_dir`, `site_dir`,
`site_url`, `theme.language`, `nav`, the `blog` plugin (Chinese category names, `long`
dates) and the search language, so shared settings stay in one file.

`hooks/i18n.py` does the cross-language work: UI strings per locale (`i18n` in the
templates), the language switcher, `hreflang`/sitemap alternates, CJK reading time,
and the English fallback for untranslated Chinese posts. See `TRANSLATION.md` for the
terminology and typography rules.

### Writing a Chinese Post

1. Copy the English post's front matter from `docs/posts/<file>.md` to
   `docs-zh/posts/<file>.md`.
2. Keep `slug`, `date` and `cover` **identical** to the English post so the two pages
   pair up (`/the-apcore-manifesto/` ↔ `/zh/the-apcore-manifesto/`).
3. Set `title` and `description` in Chinese, translate `categories` to one of
   `宣言与愿景` / `架构与运行时` / `接口与生态`, and keep `tags` in English.
4. Keep the heading structure, the `<!-- more -->` position, and all code blocks, URLs
   unchanged, and **give every Chinese heading an explicit anchor matching the English page**
   (`## 认知税 { #the-cognitive-tax }`) — the Chinese build fails when the anchor sequence
   differs (see `TRANSLATION.md`). Links to other posts can keep the English file
   name: in the Chinese build they resolve to the Chinese page (translated or fallback).
5. Run `mkdocs build -f mkdocs.zh.yml --strict`.

Any post that exists in `docs/posts/` but not in `docs-zh/posts/` is rendered in the
Chinese build from the English original with a "本文暂无中文版本" notice. Nothing is
copied into the repository, and a post switches to its translation as soon as the
file appears in `docs-zh/posts/`.

### Adding Another Language

1. Create `docs-<locale>/` with `index.md`, `tags.md`, `.authors.yml`, `posts/` and
   `assets` (a symlink to `../docs/assets`).
2. Add the locale to `LOCALES`, `SITE_PATH`, `HREFLANG`, `DOCS_DIR` and `STRINGS` in
   `hooks/i18n.py`, and add its category names to `CATEGORIES`.
3. Copy `mkdocs.zh.yml` to `mkdocs.<locale>.yml` and translate `site_name`,
   `site_description`, `site_author`, `site_url`, `theme.language`, `nav`,
   `blog.categories_allowed` and `extra.giscus.lang`.
4. Add one build line to `.github/workflows/deploy.yml` after the Chinese one
   (`mkdocs build -f mkdocs.<locale>.yml --strict`). The output goes to
   `site/<locale>/`, and the strict build fails if anything is missing.

### Comments

Giscus maps threads by `pathname`, so English pages (`/slug/`) and Chinese pages
(`/zh/slug/`) get separate GitHub Discussions threads under the same category. This is
the current behaviour and is intentional. To share one thread per article, set
`mapping: specific` (plus a term derived from the English URL) or switch to
`mapping: og:title` in `extra.giscus`.

The root `404.html` is bilingual on purpose: GitHub Pages only serves the root 404,
and the Chinese build deletes its own `site/zh/404.html` duplicate.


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
