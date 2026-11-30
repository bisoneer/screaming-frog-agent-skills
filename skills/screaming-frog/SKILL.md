---
name: screaming-frog
description: "Use when crawling a site with Screaming Frog SEO Spider."
license: MIT
compatibility: Screaming Frog SEO Spider installed (a licence unlocks configs, saved crawls, and MCP); Python 3 (standard library).
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.1
  tags: seo, screaming-frog, crawler, technical-seo, cli, mcp
  related_skills: technical-audit, site-structure, structured-data, search-program
---

# Screaming Frog SEO Spider

**In plain terms:** Runs Screaming Frog, a desktop program that visits every page of your website the way Google does, and turns its very large spreadsheet into a short list of real problems.

Runs the SEO Spider headless from the command line, exports CSVs, and triages the Internal tab into findings that `technical-audit` can prioritize. The only thing it does to the client site is crawl it; keep the crawl speed polite.

## When to Use
- "Crawl the site", "find broken links, redirects, non-indexable pages", "run Screaming Frog"
- A site too big for `technical-audit`'s one-URL-at-a-time scripts
- Before and after a migration, to compare crawls

Don't use for: deciding what to fix first (`technical-audit`, `search-program`), Search Console data (`search-console`), AI crawler access (`ai-crawler-access`).

## Prerequisites
- The SEO Spider is installed. Linux puts `screamingfrogseospider` on the PATH; macOS uses `ScreamingFrogSEOSpiderLauncher` inside the app; Windows has a separate console build, `ScreamingFrogSEOSpiderCli.exe` [S:sf-guide-general].
- Licence. The free version crawls up to 500 URLs. A licence removes that limit and unlocks saved configurations, saving and opening crawls, JavaScript rendering, custom extraction, and the API integrations [S:sf-guide-general].
- Headless first run without the UI: the user creates `licence.txt` in `~/.ScreamingFrogSEOSpider/` (licence username on line 1, key on line 2) and sets `eula.accepted` in `spider.config` there. Storage mode defaults to database [S:sf-guide-general]. Never type a licence key yourself; the user does it.
- Memory on a headless Linux box: a `-Xmx8g` line (for 8 GB) in `~/.screamingfrogseospider` [S:sf-guide-general].
- JavaScript rendering on headless Linux needs a display; use a virtual frame buffer [S:sf-guide-general].
- Anything without a CLI flag (excludes, JavaScript rendering, crawl speed) comes from a saved configuration file passed with `--config` [S:sf-guide-general]. Since version 25.0 configuration files are JSON, and the old format still loads [S:sf-v25].

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell.

| Command | Does |
|---|---|
| `python3 $S/sf_cli.py --crawl https://www.example.com/ --out seo/crawls/sf` | Prints the exact command, runs nothing |
| `python3 $S/sf_cli.py --crawl https://www.example.com/ --out seo/crawls/sf --config seo/crawls/audit.seospiderconfig --run` | Headless crawl, CSV exports into a new timestamped folder |
| `python3 $S/sf_cli.py --crawl-list urls-priority.txt --out seo/crawls/sf --run` | List mode: only the URLs in the file |
| `python3 $S/sf_cli.py --load-crawl <database-id> --out seo/crawls/sf --tabs "Internal:All,Response Codes:Client Error (4xx)" --run` | Re-export a saved crawl |
| `python3 $S/sf_triage.py --csv seo/crawls/sf/<run>/internal_all.csv --priority urls-priority.txt > seo/crawls/sf-triage.json` | Findings from the Internal:All export |

`sf_cli.py` always adds `--headless`, `--export-format csv`, and `--timestamped-output`. Tab exports are `Tab:Filter` pairs named as in the UI; bulk exports and reports use `Submenu:Name`; `--help export-tabs`, `--help bulk-export`, and `--help save-report` on the SEO Spider list every name [S:sf-guide-general].

## Procedure
1. **Scope.** Start URL for a full crawl, or `urls-priority.txt` in list mode when only money pages matter. Agree the crawl speed with the client if the server is fragile; version 25.0 added auto-throttling [S:sf-v25]. Done when the scope and config file are named in the engagement notes.
2. **Crawl.** Run `sf_cli.py` without `--run`, check the command, then run it. Done when the output lists `csv_files`.
3. **Triage.** Run `sf_triage.py`. It reports status codes, non-indexable reasons, missing titles, meta descriptions and H1s, duplicate titles, deep pages, and weakly linked pages, and flags hits on priority URLs. Done when the JSON exists and `missing_columns` is empty or explained.
4. **Rank.** The Issues tab flags over 300 issues, warnings, and opportunities, and Screaming Frog says its priorities are "not hard rules" for what to fix [S:sf-issues]. Re-rank by business value: priority URLs first, template patterns before one-off pages. Since 25.0 issues can be disabled or re-prioritized per crawl [S:sf-v25]; record any change you make.
5. **Confirm.** Before a finding goes into a developer ticket, re-check the live URL with `technical-audit`'s `url_check.py`. Done when every ticketed URL has a live check.
6. **Compare.** After fixes or a migration, compare two database crawls with `--crawl-comparison "<id>" "<id>"`, or the last two crawls in a project with `--project-crawl-comparison "true"` [S:sf-guide-general].

## MCP server (optional)
Version 24.0 added an SEO Spider MCP server [S:sf-release-history]. It needs a paid licence and database storage mode, and runs in two modes: STDIO, where the client launches the Spider headless, or Streamable HTTP, where the UI is open and serves a local URL (Screaming Frog's LM Studio example uses `http://localhost:11435/mcp`) [S:sf-guide-config]. Tools include `sf_crawl`, `sf_crawl_progress`, `sf_generate_report`, `sf_generate_bulk_export`, `sf_url_info`, and `sf_set_config_spider`. Optional Node.js tools, off by default, let the model run scripts and install npm packages, and a file tool overwrites files without warning; Screaming Frog says no one but the licensed user may access the server [S:sf-guide-config]. Leave the Node.js tools off. Connect it only with the user's approval, and have the agent ask before every tool call that writes. Use the CLI for repeatable audits and the MCP server for interactive digging.

## Pitfalls
- Exports land in the current directory unless `--output-folder` is set, and `--timestamped-output` gives each run its own folder [S:sf-guide-general]. `sf_cli.py` sets both so runs never mix.
- List mode sets crawl depth to zero, so only the listed URLs are checked [S:sf-guide-config].
- Crawl Depth counts redirects as a level. `Indexability Status` gives the reason a URL is Non-Indexable, such as canonicalised [S:sf-guide-tabs].
- Link Score is Screaming Frog's internal-link metric, not a Google metric [S:sf-guide-tabs].
- Export column names can shift between versions. `sf_triage.py` lists what it could not find in `missing_columns` and skips those checks instead of guessing.
- Screaming Frog's site returns 403 to plain fetches. Read its documentation in a real browser when you check sources.

## Verification
- `cd $S && pytest -q` passes.
- `html_urls` in the triage JSON is close to the HTML count in the crawl, and every priority URL with a problem appears under `priority_hits`.

## Sources
- [S:sf-guide-general] [S:sf-guide-tabs] [S:sf-guide-config] [S:sf-release-history] [S:sf-issues] [S:sf-v25]
