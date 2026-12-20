# ai-crawler-checker

See which AI crawlers a website lets in, in two places:

1. **robots.txt**: does the file allow GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended and the rest?
2. **The server**: is a crawler allowed in robots.txt but still refused by a firewall, CDN or bot protection rule?

No dependencies. Python 3.9+.

```bash
pip install ai-crawler-checker
ai-crawler-checker example.com
```

```
https://example.com/   robots.txt: HTTP 200

Crawler             Company       Used for                            robots.txt  Live test
-------------------------------------------------------------------------------------------
GPTBot              OpenAI        training                            blocked     403
OAI-SearchBot       OpenAI        search                              allowed     403
ClaudeBot           Anthropic     training                            allowed     200
...

Allowed in robots.txt but refused by the server: OAI-SearchBot. Check your firewall, CDN or bot protection.
```

## Options

| Option | What it does |
|---|---|
| `--path /pricing/` | Test a specific page instead of the home page |
| `--no-live` | Only read robots.txt, do not request the page |
| `--json` | Print JSON, for scripts and CI |

Run it without installing: `python -m ai_crawler_checker example.com` from the `src` folder.

## Crawlers checked

| Crawler | Company | Used for |
|---|---|---|
| GPTBot | OpenAI | Training |
| OAI-SearchBot | OpenAI | ChatGPT search |
| ChatGPT-User | OpenAI | Fetches a page when a user asks |
| ClaudeBot | Anthropic | Training |
| Claude-SearchBot | Anthropic | Search |
| Claude-User | Anthropic | Fetches a page when a user asks |
| PerplexityBot | Perplexity | Search |
| Perplexity-User | Perplexity | Fetches a page when a user asks |
| Googlebot | Google | Search and AI Overviews |
| Google-Extended | Google | Gemini training (robots.txt token only) |
| Bingbot | Microsoft | Search and Copilot |
| Applebot-Extended | Apple | AI training (robots.txt token only) |
| Meta-ExternalAgent | Meta | Training |
| CCBot | Common Crawl | Open dataset |
| Amazonbot | Amazon | Alexa and AI |
| Bytespider | ByteDance | Training |

Blocking a training crawler and blocking a search crawler are different decisions. Blocking a search crawler keeps you out of that tool's answers. More on that in [Check your robots.txt before you blame your content](https://onefaseeh.com/blog/robots-txt-ai-crawlers/).

## How the robots.txt matching works

It follows [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309), the standard Google uses, rather than Python's built-in `urllib.robotparser`:

- A crawler uses the group that names it. Only if none does, it falls back to `User-agent: *`.
- The longest matching rule wins, and Allow wins a tie.
- `*` and `$` wildcards work in paths.
- A robots.txt that returns 4xx means no rules. A 5xx or unreachable file means assume everything is blocked.

## Limits

The live test sends each crawler's user-agent string from your own machine. Some CDNs verify real crawlers by IP address, so a 200 here does not prove the real bot gets through, and a 403 can be a CDN blocking fake bots. Confirm with your server logs.

## Author

Made by [Faseeh ud Din](https://onefaseeh.com/), SEO and AI search consultant. MIT licence.
