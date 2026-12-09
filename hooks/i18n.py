"""Localisation support for the two apstack blog builds.

The blog is published twice from the same repository:

* English at ``/``      -- ``docs/``      + ``mkdocs.yml``
* Chinese at ``/zh/``   -- ``docs-zh/``   + ``mkdocs.zh.yml`` (``INHERIT: mkdocs.yml``)

Both builds load this hook. It is deliberately dependency-free (standard library
+ the PyYAML that MkDocs already ships) and does five things:

1. Puts the UI strings of the current locale into the template context as
   ``i18n`` (see ``STRINGS``), so no template has to hard-code English text.
2. Computes the language switcher target and the ``hreflang`` alternates for
   every page, mapping a page to the same path in the other locale and falling
   back to that locale's home page when the counterpart does not exist.
3. Replaces the English reading time with a CJK-based one in the Chinese build.
4. Fills posts that are not translated yet with the English original: a virtual
   ``File`` is injected in ``on_files`` so the Chinese index, categories, tags
   and feeds stay complete. Nothing is copied into the repository.
5. Post-processes ``sitemap.xml`` (``xhtml:link`` alternates) and drops the
   duplicate ``/zh/404.html``.

Each build runs in its own process, so the module-level state below is
per-build and never shared between the English and Chinese output.
"""

from __future__ import annotations

import gzip
import math
import re
import shutil
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from xml.etree import ElementTree

import yaml
from markdown.extensions.toc import slugify as markdown_slugify, unique as markdown_unique
from mkdocs.exceptions import PluginError
from mkdocs.plugins import event_priority
from mkdocs.structure.files import File

# -----------------------------------------------------------------------------
# Locale configuration
# -----------------------------------------------------------------------------

DEFAULT_LOCALE = "en"
LOCALES = ("en", "zh")  # English first: it is the x-default version
OTHER_LOCALE = {"en": "zh", "zh": "en"}

# Path prefix of each locale on blog.apstack.org and its hreflang value.
SITE_PATH = {"en": "/", "zh": "/zh/"}
HREFLANG = {"en": "en", "zh": "zh-Hans"}
OG_LOCALE = {"en": "en_US", "zh": "zh_CN"}

# Source directory of each locale, relative to the repository root.
DOCS_DIR = {"en": "docs", "zh": "docs-zh"}

# Categories: (English name, Chinese name, shared URL slug). The slug is
# identical in both locales, so /category/x/ and /zh/category/x/ always pair up.
CATEGORIES = (
    ("Manifesto & Vision", "宣言与愿景", "manifesto--vision"),
    ("Architecture & Runtime", "架构与运行时", "architecture--runtime"),
    ("Surfaces & Ecosystem", "接口与生态", "surfaces--ecosystem"),
)
CATEGORY_NAMES = {
    "en": {slug: name for name, _, slug in CATEGORIES},
    "zh": {slug: name for _, name, slug in CATEGORIES},
}
CATEGORY_SLUGS = {}
for _en_name, _zh_name, _slug in CATEGORIES:
    CATEGORY_SLUGS[_en_name] = _slug
    CATEGORY_SLUGS[_zh_name] = _slug

# Reading time for Chinese content: 450 CJK characters per minute, Latin words
# keep Material's 265 words per minute. One minute is the floor.
CJK_PER_MINUTE = 450
WORDS_PER_MINUTE = 265

FALLBACK_TITLE = "本文暂无中文版本"
FALLBACK_BODY = "以下为英文原文。"

# -----------------------------------------------------------------------------
# UI strings
# -----------------------------------------------------------------------------
# English values are byte-for-byte the text that used to be in the templates.
# Strings that contain `{name}` are HTML templates rendered with `| safe`; the
# page title is escaped before it is substituted.

STRINGS: dict[str, dict[str, Any]] = {
    "en": {
        "language_label": "EN",
        "language_switch_aria": "Language",
        "language_switch_titles": {"zh": "Read in Chinese"},
        # Header
        "main_nav_aria": "Main navigation",
        "products": "Products",
        "products_menu_aria": "Products",
        "docs": "Docs",
        "docs_menu_aria": "Docs",
        "core_group": "Core",
        "kit_group": "APCore Kit",
        "ecosystem_group": "Ecosystem",
        "architecture": "Architecture",
        "blog": "Blog",
        "tags": "Tags",
        "github": "GitHub",
        "search": "Search",
        "search_title": "Search articles (/)",
        "toggle_menu": "Toggle menu",
        # Blog post
        "back_to_blog": "Back to Blog",
        "article_info": "Article Info",
        "all_posts_short": "← All posts",
        "min_read": "{time} min read",
        # Post card
        "read_article": "Read article",
        # Comments
        "comments": "Comments",
        "comments_note_prefix": "Join the discussion via ",
        "comments_note_link": "GitHub Discussions",
        "comments_note_suffix": ".",
        # Footer
        "tagline": "AI Perceivable Stack",
        "footer_description": (
            "An open-source stack for application capabilities, tool execution, "
            "and workflow orchestration."
        ),
        "products_heading": "Products and ecosystem",
        "ecosystem_link": "Adapters and ecosystem",
        "resources_heading": "Developer resources",
        "sdk_quick_start": "SDK quick start",
        "protocol_spec": "Protocol specification",
        "release_notes": "Release and migration notes",
        "roadmap": "Roadmap",
        "community_heading": "Community",
        "github_org": "GitHub organization",
        "discussions": "Discussions and feedback",
        "contribute": "Contribute",
        "back_to_top": "Back to top",
        # Post pager
        "post_navigation_aria": "Post navigation",
        "previous_post": "← Previous",
        "next_post": "Next →",
        # Listing pages and hero
        "hero_kicker": "apstack · Engineering Blog",
        "rss_title": "Subscribe via RSS",
        "rss": "RSS Feed",
        "hero_category_title": "Category:",
        "hero_category_desc_lead": "Articles in ",
        "hero_category_desc_tail": (
            " from the AI-Perceivable Stack engineering team."
        ),
        "hero_archive_title": "Archive:",
        "hero_archive_desc_lead": "Published articles from ",
        "hero_archive_desc_tail": " across the apstack ecosystem.",
        "hero_home_lead": "Engineering the ",
        "hero_home_span": "AI-Perceivable Stack.",
        "hero_home_desc": (
            "Architecture deep dives, protocol design, and engineering notes on "
            "<strong>apcore</strong>, <strong>apcore-kit</strong>, "
            "<strong>CallPact</strong>, <strong>FlowVane</strong>, and governed "
            "agent execution."
        ),
        "topics_aria": "Blog topics",
        "all_posts": "All Posts",
        "categories": {
            "manifesto": "Manifesto &amp; Vision",
            "architecture": "Architecture &amp; Runtime",
            "surfaces": "Surfaces &amp; Ecosystem",
        },
        "browse_tags": "Browse Tags →",
        "pagination_aria": "Pagination",
        "og_site_name": "apstack Blog",
    },
    "zh": {
        "language_label": "中文",
        "language_switch_aria": "语言",
        "language_switch_titles": {"en": "阅读英文版"},
        # Header
        "main_nav_aria": "主导航",
        "products": "产品",
        "products_menu_aria": "产品",
        "docs": "文档",
        "docs_menu_aria": "文档",
        "core_group": "核心",
        "kit_group": "APCore Kit",
        "ecosystem_group": "生态",
        "architecture": "架构",
        "blog": "博客",
        "tags": "标签",
        "github": "GitHub",
        "search": "搜索",
        "search_title": "搜索文章（/）",
        "toggle_menu": "打开菜单",
        # Blog post
        "back_to_blog": "返回博客",
        "article_info": "文章信息",
        "all_posts_short": "← 全部文章",
        "min_read": "{time} 分钟阅读",
        # Post card
        "read_article": "阅读全文",
        # Comments
        "comments": "评论",
        "comments_note_prefix": "欢迎通过 ",
        "comments_note_link": "GitHub Discussions",
        "comments_note_suffix": " 参与讨论。",
        # Footer
        "tagline": "AI 可感知技术栈",
        "footer_description": "面向应用能力、工具执行与工作流编排的开源技术栈。",
        "products_heading": "产品与生态",
        "ecosystem_link": "适配器与生态",
        "resources_heading": "开发者资源",
        "sdk_quick_start": "SDK 快速入门",
        "protocol_spec": "协议规范",
        "release_notes": "版本与迁移说明",
        "roadmap": "路线图",
        "community_heading": "社区",
        "github_org": "GitHub 组织",
        "discussions": "讨论与反馈",
        "contribute": "参与贡献",
        "back_to_top": "回到顶部",
        # Post pager
        "post_navigation_aria": "文章导航",
        "previous_post": "← 上一篇",
        "next_post": "下一篇 →",
        # Listing pages and hero
        "hero_kicker": "apstack · 工程博客",
        "rss_title": "通过 RSS 订阅",
        "rss": "RSS 订阅",
        "hero_category_title": "分类：",
        "hero_category_desc_lead": "AI 可感知技术栈工程团队在",
        "hero_category_desc_tail": "分类下发布的文章。",
        "hero_archive_title": "归档：",
        "hero_archive_desc_lead": "apstack 生态中 ",
        "hero_archive_desc_tail": " 归档下发布的文章。",
        "hero_home_lead": "构建 ",
        "hero_home_span": "AI 可感知技术栈。",
        "hero_home_desc": (
            "围绕 <strong>apcore</strong>、<strong>apcore-kit</strong>、"
            "<strong>CallPact</strong>、<strong>FlowVane</strong> 与受治理的智能体"
            "执行，提供架构深入解析、协议设计与工程笔记。"
        ),
        "topics_aria": "博客主题",
        "all_posts": "全部文章",
        "categories": {
            "manifesto": "宣言与愿景",
            "architecture": "架构与运行时",
            "surfaces": "接口与生态",
        },
        "browse_tags": "浏览标签 →",
        "pagination_aria": "分页",
        "og_site_name": "apstack 博客",
    },
}

# -----------------------------------------------------------------------------
# Per-build state
# -----------------------------------------------------------------------------

_REPO: Path = Path(".")
_LOCALE: str = DEFAULT_LOCALE
_PER_PAGE: int = 9
_INDEXES: dict[str, set[str]] = {}
_FALLBACK_SLUGS: set[str] = set()


def _locale(config) -> str:
    """Return the locale of the running build (``extra.locale`` in mkdocs.yml)."""
    value = str(config.extra.get("locale", DEFAULT_LOCALE)).strip().lower()
    return value if value in LOCALES else DEFAULT_LOCALE


def _origin(config) -> str:
    """Return the scheme and host of ``site_url``, e.g. ``https://blog.apstack.org``."""
    parts = urlsplit(config.site_url or "")
    return f"{parts.scheme}://{parts.netloc}" if parts.netloc else ""


def _site_path(locale: str, url: str) -> str:
    """Turn a locale-relative URL into a site-root-relative path."""
    return SITE_PATH[locale] + url


def _absolute(config, locale: str, url: str) -> str:
    return _origin(config) + _site_path(locale, url)


# -----------------------------------------------------------------------------
# Reading the source tree
# -----------------------------------------------------------------------------

FRONT_MATTER_RE = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
CJK_RE = re.compile(r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]")
WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’._-]*")

# Heading parsing for the anchor check (see _check_translation_anchors).
FENCED_CODE_RE = re.compile(r"^(```|~~~).*?^\1[ \t]*$", re.DOTALL | re.MULTILINE)
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", re.MULTILINE)
HEADING_ANCHOR_RE = re.compile(r"[ \t]*\{[ \t]*#([^\s}]+)[^}]*\}[ \t]*$")
MISSING_ANCHOR = "<missing-anchor>"


def _read_post(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8-sig")
    match = FRONT_MATTER_RE.match(text)
    meta: dict[str, Any] = {}
    body = text
    if match:
        meta = yaml.safe_load(match.group(1)) or {}
        body = text[match.end():]
    return {
        "slug": str(meta.get("slug") or path.stem).strip(),
        "meta": meta,
        "body": body,
        "path": path,
    }


def _posts(repo: Path, locale: str) -> dict[str, dict[str, Any]]:
    """Return ``{slug: post}`` for one locale's ``posts/`` directory."""
    posts: dict[str, dict[str, Any]] = {}
    for path in sorted((repo / DOCS_DIR[locale] / "posts").glob("*.md")):
        post = _read_post(path)
        posts[post["slug"]] = post
    return posts


def _effective_posts(repo: Path, locale: str) -> dict[str, dict[str, Any]]:
    """Posts the given locale will publish: translations override the English original."""
    posts = _posts(repo, "en")
    if locale != "en":
        posts.update(_posts(repo, locale))
    return posts


def _slugify(name: str, separator: str = "-") -> str:
    slug = re.sub(r"[^a-z0-9]+", separator, name.lower()).strip(separator)
    return slug or name


def _category_slugs(meta: dict[str, Any]) -> list[str]:
    slugs = []
    for name in meta.get("categories") or []:
        name = str(name)
        slugs.append(CATEGORY_SLUGS.get(name) or _slugify(name))
    return slugs


def _year(date: Any) -> str | None:
    if date is None:
        return None
    if hasattr(date, "year"):
        return str(date.year)
    match = re.match(r"(\d{4})", str(date))
    return match.group(1) if match else None


def _strip_inline(text: str) -> str:
    """Reduce inline markdown to the text Python-Markdown would slugify."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"(\*\*|__)(.+?)\1", r"\2", text)
    text = re.sub(r"(\*|_)(.+?)\1", r"\2", text)
    text = re.sub(r"~~(.+?)~~", r"\1", text)
    return text.strip()


def _heading_anchors(markdown: str, *, require_explicit: bool = False) -> list[str]:
    """Heading anchors in document order.

    English pages are parsed the way the ``toc`` extension renders them
    (explicit ``{#id}`` first, otherwise Python-Markdown's slugify). Chinese
    pages must declare every anchor explicitly, so a heading without one is
    reported as ``MISSING_ANCHOR`` instead of a generated slug.
    """
    text = HTML_COMMENT_RE.sub("", FENCED_CODE_RE.sub("", markdown))
    anchors: list[str] = []
    used: set[str] = set()
    for match in HEADING_RE.finditer(text):
        raw = match.group(2)
        explicit = HEADING_ANCHOR_RE.search(raw)
        if explicit:
            anchor = explicit.group(1)
            used.add(anchor)
        elif require_explicit:
            anchor = MISSING_ANCHOR
        else:
            anchor = markdown_unique(markdown_slugify(_strip_inline(raw), "-"), used)
        anchors.append(anchor)
    return anchors


def _check_translation_anchors(repo: Path) -> None:
    """Fail the Chinese build when a translation's heading anchors differ from English."""
    english = _posts(repo, "en")
    for slug, translation in sorted(_posts(repo, "zh").items()):
        original = english.get(slug)
        if original is None:
            continue
        expected = _heading_anchors(original["body"])
        found = _heading_anchors(translation["body"], require_explicit=True)
        if expected == found:
            continue
        raise PluginError(
            "Chinese heading anchors must match the English post exactly "
            "(one { #anchor } per heading, same order -- see TRANSLATION.md).\n"
            f"  English: {original['path']}\n"
            f"  Chinese: {translation['path']}\n"
            f"  headings without an explicit anchor: {found.count(MISSING_ANCHOR)}\n"
            f"  expected: {expected}\n"
            f"  found:    {found}"
        )


def _url_index(repo: Path, locale: str, per_page: int) -> set[str]:
    """All locale-relative URLs this locale will generate (posts, views, pagination)."""
    posts = _effective_posts(repo, locale)
    urls = {"", "tags/"}
    views: dict[str, int] = {"": len(posts)}

    for post in posts.values():
        urls.add(f"{post['slug']}/")
        year = _year(post["meta"].get("date"))
        if year:
            key = f"archive/{year}/"
            views[key] = views.get(key, 0) + 1
        for slug in _category_slugs(post["meta"]):
            key = f"category/{slug}/"
            views[key] = views.get(key, 0) + 1

    for view, count in views.items():
        urls.add(view)
        if per_page > 0:
            for page in range(2, math.ceil(count / per_page) + 1):
                urls.add(f"{view}page/{page}/")
    return urls


def _index(locale: str) -> set[str]:
    if locale not in _INDEXES:
        _INDEXES[locale] = _url_index(_REPO, locale, _PER_PAGE)
    return _INDEXES[locale]


def _counterpart(locale: str, url: str) -> str | None:
    """Locale-relative URL of ``url`` in the other locale, or ``None``."""
    other = OTHER_LOCALE[locale]
    return url if url in _index(other) else None


# -----------------------------------------------------------------------------
# Hooks
# -----------------------------------------------------------------------------


def on_config(config):
    global _REPO, _LOCALE, _PER_PAGE

    _INDEXES.clear()
    _FALLBACK_SLUGS.clear()
    _REPO = Path(config.config_file_path).resolve().parent
    _LOCALE = _locale(config)

    blog = config.plugins.get("material/blog")
    if blog is not None:
        _PER_PAGE = getattr(blog.config, "pagination_per_page", _PER_PAGE)

    if _LOCALE == "zh" and blog is not None:
        # Keep Chinese category slugs identical to the English ones so that
        # /category/x/ and /zh/category/x/ always pair up, and avoid
        # percent-encoded CJK URLs.
        def slugify_category(name: str, separator: str = "-") -> str:
            return CATEGORY_SLUGS.get(str(name)) or _slugify(str(name), separator)

        blog.config.categories_slugify = slugify_category
    return config


def on_env(env, *, config, files):
    """Provide defaults for templates that render without a page (404, sitemap)."""
    other = OTHER_LOCALE[_LOCALE]
    env.globals.update(
        {
            "i18n": STRINGS[_LOCALE],
            "locale": _LOCALE,
            "og_locale": OG_LOCALE[_LOCALE],
            "og_locale_alternate": OG_LOCALE[OTHER_LOCALE[_LOCALE]],
            "locale_home": _site_path(_LOCALE, ""),
            "other_locale": other,
            "other_locale_url": _site_path(other, ""),
            "language_switch": _language_switch(_LOCALE, ""),
            "hreflang_links": _hreflang_links(config, _LOCALE, "", None),
        }
    )
    return env


def on_files(files, *, config):
    """Inject the English original for posts that have no Chinese translation yet."""
    if _LOCALE != "zh":
        return files

    translated = set(_posts(_REPO, "zh"))
    _check_translation_anchors(_REPO)
    pending = {
        slug: post
        for slug, post in _posts(_REPO, "en").items()
        if slug not in translated
    }
    if not pending:
        return files

    temp_dir = _REPO / ".cache" / "zh-fallback"
    shutil.rmtree(temp_dir, ignore_errors=True)
    temp_dir.mkdir(parents=True, exist_ok=True)

    for slug, post in pending.items():
        target = temp_dir / post["path"].name
        target.write_text(_fallback_markdown(post), encoding="utf-8")
        file = File(
            f"posts/{post['path'].name}",
            config.docs_dir,
            config.site_dir,
            config.use_directory_urls,
        )
        file.abs_src_path = str(target)
        files.append(file)
        _FALLBACK_SLUGS.add(slug)
    return files


@event_priority(-100)
def on_page_content(html, *, page, config, files):
    """Override the reading time of translated Chinese posts."""
    if _LOCALE != "zh" or page is None:
        return html
    if not page.file.src_path.startswith("posts/"):
        return html
    slug = str(page.meta.get("slug") or Path(page.file.src_path).stem).strip()
    if slug in _FALLBACK_SLUGS:
        return html
    if page.meta.get("readtime"):
        # The author set `readtime` in the front matter; leave it alone.
        return html
    page.config.readtime = _zh_readtime(page.markdown)
    return html


def on_page_context(context, *, page, config, nav):
    if page is None:
        return context

    locale = _LOCALE
    other = OTHER_LOCALE[locale]
    url = page.url or ""
    counterpart = _counterpart(locale, url)

    context["i18n"] = STRINGS[locale]
    context["locale"] = locale
    context["og_locale"] = OG_LOCALE[locale]
    context["og_locale_alternate"] = OG_LOCALE[other]
    context["locale_home"] = _site_path(locale, "")
    context["other_locale"] = other
    context["other_locale_url"] = _site_path(other, counterpart or "")
    context["language_switch"] = _language_switch(locale, counterpart)
    context["hreflang_links"] = _hreflang_links(config, locale, url, counterpart)
    return context


def on_post_build(config):
    site_dir = Path(config.site_dir)
    if _LOCALE == "zh":
        # GitHub Pages only serves the root 404 page, which is bilingual.
        duplicate_404 = site_dir / "404.html"
        if duplicate_404.exists():
            duplicate_404.unlink()
    _add_sitemap_alternates(site_dir, config)


# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------


def _language_switch(locale: str, counterpart: str | None) -> dict[str, dict[str, str]]:
    other = OTHER_LOCALE[locale]
    return {
        "current": {"locale": locale, "label": STRINGS[locale]["language_label"]},
        "other": {
            "locale": other,
            "label": STRINGS[other]["language_label"],
            "href": _site_path(other, counterpart or ""),
            "hreflang": HREFLANG[other],
            "title": STRINGS[locale]["language_switch_titles"].get(
                other, STRINGS[other]["language_label"]
            ),
        },
    }


def _hreflang_links(config, locale: str, url: str, counterpart: str | None) -> list[dict[str, str]]:
    if locale == "en":
        en_url, zh_url = url, counterpart or ""
    else:
        en_url, zh_url = counterpart or "", url
    en_abs = _absolute(config, "en", en_url)
    zh_abs = _absolute(config, "zh", zh_url)
    return [
        {"hreflang": HREFLANG["en"], "url": en_abs},
        {"hreflang": HREFLANG["zh"], "url": zh_abs},
        {"hreflang": "x-default", "url": en_abs},
    ]


def _fallback_markdown(post: dict[str, Any]) -> str:
    """English original with a Chinese notice and Chinese categories."""
    meta = dict(post["meta"])
    categories = [str(name) for name in meta.get("categories") or []]
    meta["categories"] = [
        CATEGORY_NAMES["zh"].get(CATEGORY_SLUGS.get(name, ""), name) for name in categories
    ]
    front = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False).rstrip()
    notice = f'!!! note "{FALLBACK_TITLE}"\n    {FALLBACK_BODY}\n'
    return f"---\n{front}\n---\n\n{notice}\n{post['body'].lstrip()}"


def _zh_readtime(markdown: str) -> int:
    text = re.sub(r"```.*?```", " ", markdown, flags=re.DOTALL)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    cjk = len(CJK_RE.findall(text))
    words = len(WORD_RE.findall(text))
    minutes = math.ceil(cjk / CJK_PER_MINUTE + words / WORDS_PER_MINUTE)
    return max(1, minutes)


SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML_NS = "http://www.w3.org/1999/xhtml"


def _add_sitemap_alternates(site_dir: Path, config) -> None:
    """Add ``xhtml:link`` language alternates to the generated sitemap.xml."""
    path = site_dir / "sitemap.xml"
    if not path.exists():
        return

    ElementTree.register_namespace("", SITEMAP_NS)
    ElementTree.register_namespace("xhtml", XHTML_NS)
    namespace = f"{{{SITEMAP_NS}}}"
    site_url = config.site_url or ""

    tree = ElementTree.parse(path)
    root = tree.getroot()
    for url_element in root.findall(f"{namespace}url"):
        loc = (url_element.findtext(f"{namespace}loc") or "").strip()
        if not loc.startswith(site_url):
            continue
        url = loc[len(site_url):]
        counterpart = _counterpart(_LOCALE, url)
        for link in _hreflang_links(config, _LOCALE, url, counterpart):
            element = ElementTree.SubElement(url_element, f"{{{XHTML_NS}}}link")
            element.set("rel", "alternate")
            element.set("hreflang", link["hreflang"])
            element.set("href", link["url"])

    ElementTree.indent(tree, space="    ")
    tree.write(path, encoding="utf-8", xml_declaration=True)

    compressed = Path(f"{path}.gz")
    if compressed.exists():
        compressed.write_bytes(gzip.compress(path.read_bytes(), mtime=0))
