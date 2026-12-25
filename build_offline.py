#!/usr/bin/env python3
"""Build a single offline HTML page from the project's web directory.

Usage: python3 build_offline.py OUTPUT.html [--root PROJECT_DIRECTORY]
"""
import argparse
import html
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


def check_css(css, name):
    """Reject unresolved CSS dependencies that would break the standalone page."""
    without_comments = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    if re.search(r"@import\b", without_comments, re.I):
        raise ValueError(f"{name}: CSS imports must be inlined first")
    for match in re.finditer(r"""url\(\s*(["']?)(.*?)\1\s*\)""", without_comments, re.I | re.S):
        url = match.group(2).strip()
        if not url.lower().startswith(("data:", "#")):
            raise ValueError(f"{name}: unresolved CSS URL {url!r}")


def local_asset(web, value):
    url = urlsplit(value)
    if url.scheme or url.netloc or not url.path or url.path.startswith("//"):
        raise ValueError(f"Expected a local asset, got {value!r}")
    path = unquote(url.path)
    asset = (web / path.lstrip("/")).resolve()
    if not asset.is_relative_to(web):
        raise ValueError(f"Asset is outside the web directory: {value!r}")
    if not asset.is_file():
        raise ValueError(f"Asset not found: {value!r}")
    return asset


def attributes(items, omitted):
    return "".join(
        " " + key + ("" if value is None else '="' + html.escape(value, quote=True) + '"')
        for key, value in items if key not in omitted
    )


class Inliner(HTMLParser):
    def __init__(self, source, web):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.web = web
        self.lines = [0]
        self.lines.extend(m.end() for m in re.finditer("\n", source))
        self.replacements = []
        self.script = None
        self.in_style = False
        self.inputs = set()

    def source_offset(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_startendtag(self, tag, attrs):
        if tag == "script":
            raise ValueError("Self-closing script tags are unsupported")
        self.handle_starttag(tag, attrs)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        start = self.source_offset()
        end = start + len(self.get_starttag_text())
        if tag == "base":
            raise ValueError("A base element would change local asset resolution")
        if tag == "style":
            self.in_style = True
        if "style" in values and values["style"]:
            check_css(values["style"], "inline style")
        if tag == "link" and "href" in values:
            rel = (values.get("rel") or "").lower().split()
            if "stylesheet" not in rel or "alternate" in rel or "disabled" in values:
                raise ValueError("Unsupported link element; only ordinary stylesheets can be inlined")
            asset = local_asset(self.web, values["href"] or "")
            self.inputs.add(asset)
            css = asset.read_text(encoding="utf-8")
            check_css(css, asset.name)
            if re.search(r"</style(?=[\s/>])", css, re.I):
                raise ValueError(f"{asset.name}: unsafe closing style tag")
            attrs_text = attributes(attrs, {"rel", "href", "integrity", "crossorigin", "referrerpolicy"})
            self.replacements.append((start, end, f"<style{attrs_text}>\n{css}\n</style>"))
        elif tag == "script" and "src" in values:
            if "async" in values or "defer" in values or (values.get("type") or "").lower() == "module":
                raise ValueError("Async, deferred, and module scripts require a separate bundler")
            asset = local_asset(self.web, values["src"] or "")
            self.inputs.add(asset)
            js = asset.read_text(encoding="utf-8")
            if re.search(r"</script(?=[\s/>])|<!--", js, re.I):
                raise ValueError(f"{asset.name}: unsafe HTML sequence in script")
            attrs_text = attributes(attrs, {"src", "integrity", "crossorigin", "referrerpolicy"})
            self.script = (start, end, f"<script{attrs_text}>\n{js}\n</script>")
        elif tag in {"img", "iframe", "audio", "video", "source", "track", "embed", "input", "object"}:
            for key in ("src", "poster", "data"):
                value = values.get(key)
                if value and not value.lower().startswith("data:"):
                    raise ValueError(f"Unresolved {tag} {key}: {value!r}")
            if values.get("srcset"):
                raise ValueError("srcset must be embedded before packaging")

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False
        if tag == "script" and self.script:
            start, body_start, replacement = self.script
            close_start = self.source_offset()
            if self.source[body_start:close_start].strip():
                raise ValueError("External script contains unexpected inline content")
            close_end = self.source.find(">", close_start)
            if close_end == -1:
                raise ValueError("Unclosed script element")
            self.replacements.append((start, close_end + 1, replacement))
            self.script = None

    def handle_data(self, data):
        if self.in_style:
            check_css(data, "inline style")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Destination HTML file")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent,
                        help="Project root containing web/index.html")
    args = parser.parse_args()
    web = (args.root / "web").resolve()
    index = web / "index.html"
    try:
        source = index.read_text(encoding="utf-8")
        inliner = Inliner(source, web)
        inliner.feed(source)
        inliner.close()
        if inliner.script:
            raise ValueError("Unclosed external script element")
        output = args.output.resolve()
        if output == index or output in inliner.inputs:
            raise ValueError("Output would overwrite a source file")
        for start, end, replacement in sorted(inliner.replacements, reverse=True):
            source = source[:start] + replacement + source[end:]
        output.write_text(source, encoding="utf-8")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"build_offline: {exc}\n")
    print(output)


if __name__ == "__main__":
    main()
