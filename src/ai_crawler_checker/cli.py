"""Command line: ai-crawler-checker example.com [--path /pricing/] [--json] [--no-live]"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

from . import __version__
from .bots import BOTS
from .robots import is_allowed, parse, rules_for

TIMEOUT = 15


def _url(site: str) -> urllib.parse.SplitResult:
    if "://" not in site:
        site = "https://" + site
    parts = urllib.parse.urlsplit(site)
    if not parts.netloc:
        raise SystemExit(f"Not a website address: {site}")
    return parts


def _status(url: str, agent: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": agent, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return str(resp.status)
    except urllib.error.HTTPError as e:
        return str(e.code)
    except Exception as e:  # network errors, timeouts, TLS
        return type(e).__name__


def fetch_robots(base: str) -> tuple[int | None, str]:
    req = urllib.request.Request(base + "/robots.txt", headers={"User-Agent": f"ai-crawler-checker/{__version__}"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return None, ""


def check(site: str, path: str | None = None, live: bool = True) -> dict:
    parts = _url(site)
    base = f"{parts.scheme}://{parts.netloc}"
    path = path or parts.path or "/"
    code, text = fetch_robots(base)
    # RFC 9309: a 4xx robots.txt means no rules; 5xx or unreachable means assume full disallow.
    unreachable = code is None or code >= 500
    groups = parse(text) if code == 200 else []
    rows = []
    for token, company, purpose, agent in BOTS:
        rules, group = rules_for(groups, token)
        allowed = False if unreachable else is_allowed(rules, path)
        row = {"bot": token, "company": company, "purpose": purpose,
               "robots_txt": "allowed" if allowed else "blocked", "group": group}
        if live and agent:
            row["live_status"] = _status(base + path, agent)
        rows.append(row)
    return {"site": base, "path": path, "robots_txt_status": code, "bots": rows}


def _print_table(result: dict, live: bool) -> None:
    print(f"\n{result['site']}{result['path']}   robots.txt: HTTP {result['robots_txt_status']}\n")
    head = f"{'Crawler':<20}{'Company':<14}{'Used for':<36}{'robots.txt':<12}"
    if live:
        head += "Live test"
    print(head)
    print("-" * len(head))
    for r in result["bots"]:
        line = f"{r['bot']:<20}{r['company']:<14}{r['purpose']:<36}{r['robots_txt']:<12}"
        if live:
            line += r.get("live_status", "n/a")
        print(line)
    blocked_search = [r["bot"] for r in result["bots"] if r["robots_txt"] == "blocked" and "search" in r["purpose"]]
    refused = [r["bot"] for r in result["bots"] if r.get("live_status", "200")[:1] in ("4", "5") and r["robots_txt"] == "allowed"]
    print()
    if blocked_search:
        print("Search crawlers blocked in robots.txt: " + ", ".join(blocked_search) + ". These keep you out of AI search answers.")
    if refused:
        print("Allowed in robots.txt but refused by the server: " + ", ".join(refused) + ". Check your firewall, CDN or bot protection.")
    if live:
        print("Live test sends each crawler's user-agent from your machine. Some CDNs verify real bots by IP, so confirm in your server logs.")
    print("Guide: https://onefaseeh.com/blog/robots-txt-ai-crawlers/")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="ai-crawler-checker", description="See which AI crawlers a site lets in.")
    p.add_argument("site", help="domain or URL, e.g. example.com or https://example.com/pricing/")
    p.add_argument("--path", help="path to test (default: the URL's path or /)")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.add_argument("--no-live", action="store_true", help="only read robots.txt, do not request the page")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = p.parse_args(argv)
    live = not a.no_live
    result = check(a.site, a.path, live)
    if a.json:
        json.dump(result, sys.stdout, indent=2)
        print()
    else:
        _print_table(result, live)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
