#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD_PATH = ROOT / 'content' / 'part-2-what-happens-to-our-data.md'
HTML_PATH = ROOT / 'part-2-what-happens-to-our-data.html'


def stat_mtime(path: Path) -> int | None:
    try:
        return path.stat().st_mtime_ns
    except FileNotFoundError:
        return None


def sync(direction: str) -> None:
    subprocess.run(
        ['python3', str(ROOT / 'scripts' / 'sync_article.py'), direction],
        cwd=str(ROOT),
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description='Watch md/html article files and keep them synced.')
    parser.add_argument('--interval', type=float, default=0.75, help='Polling interval in seconds.')
    parser.add_argument('--once', action='store_true', help='Run one sync check and exit.')
    args = parser.parse_args()

    last_state = {}

    while True:
        current_state = {
            'md': stat_mtime(MD_PATH),
            'html': stat_mtime(HTML_PATH),
        }

        if last_state and current_state != last_state:
            md_changed = current_state['md'] != last_state.get('md')
            html_changed = current_state['html'] != last_state.get('html')

            if md_changed and (not html_changed or (current_state['md'] or 0) > (current_state['html'] or 0)):
                sync('md-to-html')
            elif html_changed and (not md_changed or (current_state['html'] or 0) >= (current_state['md'] or 0)):
                sync('html-to-md')

        last_state = current_state

        if args.once:
            break

        time.sleep(args.interval)


if __name__ == '__main__':
    main()
