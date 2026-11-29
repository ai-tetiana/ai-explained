#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html as html_lib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD_PATH = ROOT / 'content' / 'part-2-what-happens-to-our-data.md'
HTML_PATH = ROOT / 'part-2-what-happens-to-our-data.html'
START_MARK = '<!-- ARTICLE_BODY_START -->'
END_MARK = '<!-- ARTICLE_BODY_END -->'


def inline_md_to_html(text: str) -> str:
    text = html_lib.escape(text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', text)
    text = re.sub(r'__([^_]+)__', r'<strong>\1</strong>', text)
    text = re.sub(r'_([^_]+)_', r'<em>\1</em>', text)
    return text


def split_table_row(line: str) -> list[str] | None:
    stripped = line.strip()
    if not stripped.startswith('|') or not stripped.endswith('|'):
        return None
    return [cell.strip() for cell in stripped[1:-1].split('|')]


def is_table_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r':?-{3,}:?', cell) for cell in cells)


def md_to_html(markdown: str) -> str:
    lines = markdown.splitlines()
    if lines and lines[0].startswith('# '):
        title_line = lines[0][2:].strip()
        if title_line == 'What Happens to Our Data When We Use AI?':
            lines = lines[1:]
    html_blocks: list[str] = []
    paragraph: list[str] = []
    list_items: list[str] = []
    blockquote_lines: list[str] = []
    table_rows: list[list[str]] = []
    in_code = False
    code_lang = ''
    code_lines: list[str] = []
    in_raw_html = False
    raw_html_div_depth = 0
    raw_html_lines: list[str] = []

    def flush_paragraph():
        nonlocal paragraph
        if paragraph:
            text = ' '.join(part.strip() for part in paragraph if part.strip())
            if text:
                html_blocks.append(f'<p>{inline_md_to_html(text)}</p>')
            paragraph = []

    def flush_raw_html():
        nonlocal raw_html_lines, in_raw_html, raw_html_div_depth
        if raw_html_lines:
            html_blocks.append('\n'.join(raw_html_lines))
            raw_html_lines = []
            in_raw_html = False
            raw_html_div_depth = 0

    def flush_list():
        nonlocal list_items
        if list_items:
            html_blocks.append('<ul>' + ''.join(f'<li>{inline_md_to_html(item)}</li>' for item in list_items) + '</ul>')
            list_items = []

    def flush_blockquote():
        nonlocal blockquote_lines
        if blockquote_lines:
            inner = '\n'.join(blockquote_lines)
            html_blocks.append(f'<blockquote>{inline_md_to_html(inner)}</blockquote>')
            blockquote_lines = []

    def flush_table():
        nonlocal table_rows
        if table_rows:
            headers = ''.join(
                f'<th scope="col">{inline_md_to_html(cell)}</th>'
                for cell in table_rows[0]
            )
            body = ''.join(
                '<tr>' + ''.join(f'<td>{inline_md_to_html(cell)}</td>' for cell in row) + '</tr>'
                for row in table_rows[1:]
            )
            table = f'<table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table>'
            html_blocks.append(
                f'<div class="table-wrap" role="region" aria-label="Scrollable table" tabindex="0">{table}</div>'
            )
            table_rows = []

    def flush_code():
        nonlocal code_lines, code_lang
        if code_lines:
            content = '\n'.join(code_lines)
            html_blocks.append(f'<pre><code>{html_lib.escape(content)}</code></pre>')
            code_lines = []
            code_lang = ''

    for line_index, raw_line in enumerate(lines):
        line = raw_line.rstrip()

        if in_raw_html:
            raw_html_lines.append(line)
            raw_html_div_depth += line.count('<div') - line.count('</div>')
            if raw_html_div_depth <= 0:
                flush_raw_html()
            continue

        table_cells = split_table_row(line)
        if table_rows:
            if table_cells and is_table_separator(table_cells):
                continue
            if table_cells:
                table_rows.append(table_cells)
                continue
            flush_table()
        elif table_cells and line_index + 1 < len(lines):
            next_cells = split_table_row(lines[line_index + 1])
            if next_cells and is_table_separator(next_cells):
                flush_paragraph()
                flush_list()
                flush_blockquote()
                table_rows.append(table_cells)
                continue

        if line.startswith('```'):
            flush_paragraph()
            flush_list()
            flush_blockquote()
            flush_table()
            if in_code:
                flush_code()
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            code_lines.append(line)
            continue

        if line.strip().startswith('<div'):
            raw_html_lines = [line]
            raw_html_div_depth = line.count('<div') - line.count('</div>')
            in_raw_html = True
            if raw_html_div_depth <= 0:
                flush_raw_html()
            continue

        if not line.strip():
            flush_paragraph()
            flush_list()
            flush_blockquote()
            continue

        if line.startswith('> '):
            flush_paragraph()
            flush_list()
            blockquote_lines.append(line[2:].strip())
            continue

        if line.startswith('- '):
            flush_paragraph()
            flush_blockquote()
            list_items.append(line[2:].strip())
            continue

        heading_match = re.match(r'^(#{1,6}) (.*)$', line)
        if heading_match:
            flush_paragraph()
            flush_list()
            flush_blockquote()
            level = len(heading_match.group(1))
            title = heading_match.group(2).strip()
            html_blocks.append(f'<h{level}>{inline_md_to_html(title)}</h{level}>')
            continue

        if line.strip() == '---':
            flush_paragraph()
            flush_list()
            flush_blockquote()
            html_blocks.append('<hr />')
            continue

        paragraph.append(line.strip())

    flush_paragraph()
    flush_list()
    flush_blockquote()
    flush_table()
    if in_code:
        flush_code()

    return '\n'.join(html_blocks)


def html_to_md(html_fragment: str) -> str:
    html_fragment = html_fragment.strip()
    if not html_fragment:
        return ''

    text = html_fragment
    text = text.replace('<hr />', '\n---\n')
    text = re.sub(r'</h([1-6])>', lambda m: '\n\n', text)
    text = re.sub(r'<h([1-6])[^>]*>(.*?)</h\1>', lambda m: f"\n\n{'#' * int(m.group(1))} {strip_tags(m.group(2))}\n", text, flags=re.S)
    text = re.sub(r'<blockquote[^>]*>(.*?)</blockquote>', lambda m: f"\n\n> {strip_tags(m.group(1)).replace(chr(10), ' ')}\n", text, flags=re.S)
    text = re.sub(r'<p[^>]*>(.*?)</p>', lambda m: f"\n\n{strip_tags(m.group(1))}\n", text, flags=re.S)
    text = re.sub(r'<li[^>]*>(.*?)</li>', lambda m: f"\n- {strip_tags(m.group(1))}", text, flags=re.S)
    text = re.sub(r'<ul[^>]*>', '\n', text)
    text = re.sub(r'</ul>', '\n', text)
    text = re.sub(r'<div class="mermaid-card">(.*?)</div>', lambda m: f"\n\n{m.group(0)}\n\n", text, flags=re.S)
    text = re.sub(r'<pre><code>(.*?)</code></pre>', lambda m: f"\n```\n{html_lib.unescape(strip_tags(m.group(1)))}\n```\n", text, flags=re.S)
    text = re.sub(r'<strong>(.*?)</strong>', r'**\1**', text, flags=re.S)
    text = re.sub(r'<em>(.*?)</em>', r'*\1*', text, flags=re.S)
    text = re.sub(r'<code>(.*?)</code>', r'`\1`', text, flags=re.S)
    text = re.sub(r'<[^>]+>', '', text)
    text = text.replace('&nbsp;', ' ')
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip() + '\n'


def strip_tags(value: str) -> str:
    return re.sub(r'<[^>]+>', '', value)


def update_md_from_html() -> None:
    html_text = HTML_PATH.read_text(encoding='utf-8')
    match = re.search(rf'{re.escape(START_MARK)}(.*?){re.escape(END_MARK)}', html_text, re.S)
    if not match:
        raise RuntimeError(f'Could not find article markers in {HTML_PATH}')
    body_html = match.group(1)
    md = html_to_md(body_html)
    MD_PATH.write_text(md, encoding='utf-8')
    print(f'Updated {MD_PATH} from {HTML_PATH}')


def update_html_from_md() -> None:
    md = MD_PATH.read_text(encoding='utf-8')
    rendered = md_to_html(md)
    html_text = HTML_PATH.read_text(encoding='utf-8')
    match = re.search(rf'{re.escape(START_MARK)}(.*?){re.escape(END_MARK)}', html_text, re.S)
    if not match:
        raise RuntimeError(f'Could not find article markers in {HTML_PATH}')
    updated_html = html_text[:match.start()] + START_MARK + '\n' + rendered + '\n' + END_MARK + html_text[match.end():]
    HTML_PATH.write_text(updated_html, encoding='utf-8')
    print(f'Updated {HTML_PATH} from {MD_PATH}')


def main() -> None:
    parser = argparse.ArgumentParser(description='Keep the markdown and HTML article in sync.')
    parser.add_argument('direction', choices=['md-to-html', 'html-to-md', 'sync'], help='Direction of the sync.')
    args = parser.parse_args()

    if args.direction in {'md-to-html', 'sync'}:
        update_html_from_md()
    if args.direction in {'html-to-md', 'sync'}:
        update_md_from_html()


if __name__ == '__main__':
    main()
