"""Pre-process GitHub README markdown for Qt's importer.

GitHub READMEs routinely mix raw HTML with markdown (centered divs, badge
``<a><img></a>`` blocks, ``<br>``, ``<details>``…). Qt's ``QTextDocument``
Markdown importer gives up when it meets some of those HTML blocks — e.g.
``sindresorhus/awesome`` renders to an almost empty document. Converting the
HTML to equivalent markdown (or stripping it) keeps the content intact.
"""
from __future__ import annotations

import re

_COMMENT = re.compile(r"<!--.*?-->", re.S)
_ANCHOR = re.compile(r"<a\b([^>]*)>(.*?)</a\s*>", re.I | re.S)
_HREF = re.compile(r"""href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I)
_IMG = re.compile(r"<img\b[^>]*>", re.I)
_ALT = re.compile(r"""alt\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I)
_BR = re.compile(r"<br\s*/?>", re.I)
_HR = re.compile(r"<hr\s*/?>", re.I)
_TAG = re.compile(r"</?[A-Za-z][^>]*>")
_MULTI_NL = re.compile(r"\n{3,}")
_FENCE = "```"


def _first(match: re.Match | None) -> str:
    if match is None:
        return ""
    return next((group for group in match.groups() if group), "")


def _img_to_text(match: re.Match) -> str:
    """A badge image becomes its alt text (images are not fetched anyway)."""
    return _first(_ALT.search(match.group(0)))


def _anchor_to_markdown(match: re.Match) -> str:
    attrs, inner = match.group(1), match.group(2)
    href = _first(_HREF.search(attrs))
    inner = _IMG.sub(_img_to_text, inner)
    inner = _BR.sub(" ", inner)
    inner = _TAG.sub("", inner).strip()
    if not href:
        return inner
    return f"[{inner or href}]({href})"


def _convert_line(line: str) -> str:
    """Turn HTML on one line into markdown; de-indent lines that came from HTML.

    HTML blocks are typically tab/space indented (``<div>`` children). Left
    indented, the converted text would read as an indented code block, so any
    line whose HTML was rewritten loses its leading whitespace.
    """
    work = _ANCHOR.sub(_anchor_to_markdown, line)
    work = _IMG.sub(_img_to_text, work)
    work = _BR.sub(" ", work)
    work = _HR.sub("---", work)
    stripped = _TAG.sub("", work)
    if stripped != line:
        return stripped.strip()
    return line


def prepare_readme_markdown(markdown: str) -> str:
    """Return markdown with raw HTML converted so Qt can import it."""
    if not markdown:
        return ""
    text = _COMMENT.sub("", markdown)
    lines: list[str] = []
    in_fence = False
    for line in text.split("\n"):
        if line.lstrip().startswith(_FENCE):
            in_fence = not in_fence
            lines.append(line)
            continue
        lines.append(line if in_fence else _convert_line(line))
    return _MULTI_NL.sub("\n\n", "\n".join(lines))
