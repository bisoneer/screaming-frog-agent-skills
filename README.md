# screaming-frog-agent-skills

## What this does, in plain English

Screaming Frog SEO Spider is a desktop program that visits every page of a website the way Google does and lists what it finds on each one: broken links, missing titles, redirects, pages hidden from search, and much more. Its exports are huge spreadsheets.

This skill teaches an AI assistant that can work on your computer, such as Claude Code, Cursor, Codex, or Hermes Agent, how to use Screaming Frog SEO Spider for you. It runs the crawl for you and turns those spreadsheets into a short list of the problems worth fixing, most important first. The free version of Screaming Frog checks up to 500 URLs (page addresses) per crawl. A paid licence removes that limit.

It is an add-on for [ai-seo](https://github.com/jbrck/ai-seo), a collection of skills for getting a business found in Google and in AI answers, but it also works on its own. It is not made or endorsed by the company behind Screaming Frog SEO Spider.

## What the skill does

| Skill | What it does |
|---|---|
| [`screaming-frog`](skills/screaming-frog/SKILL.md) | Runs Screaming Frog, a desktop program that visits every page of your website the way Google does, and turns its very large spreadsheet into a short list of real problems. |

The skill's small programs (scripts) need only Python 3 and have their own tests. They never see your Screaming Frog licence key, which stays in Screaming Frog's own settings.

## How I built these skills

I link every fact about Google, the AI companies, or a vendor to the official page it came from. A script re-checks those pages, so I know when to fix a skill because the facts changed.

- Every claim about how a search engine, AI system, or vendor behaves cites its source as `[S:<id>]`. The file `sources/registry.json` lists each source with its address and the date I last checked it.
- `tools/check_sources.py` re-fetches every source and flags pages that changed or moved, so I re-read the skills that rest on them.
- I summarize facts about the tool from the vendor's own documentation and don't copy it.
- The scripts use only Python 3's standard library and come with offline tests. They never read or store your licence key, which stays in Screaming Frog's own settings. CI runs the validator (`tools/validate_skills.py`) and the tests on every push.
- I wrote the skill and scripts for this repository; see [NOTICE.md](NOTICE.md).

## Install

One command adds it to Claude Code or Hermes Agent. For other AI assistants, copy or link the `skills` folder to wherever that assistant looks for skills.

The skills follow the open [Agent Skills](https://agentskills.io/specification) format, one `skills/<name>/SKILL.md` folder each, and the repo root is an [Agent Plugins](https://agent-plugins.org/) 1.0.0 package (`plugin.json`), so any agent that reads either format can use them. Nothing here is tied to one agent.

### As a plugin

Claude Code, from the `ai-seo` marketplace:

```
/plugin marketplace add jbrck/ai-seo
/plugin install screaming-frog-agent-skills@ai-seo
```

Hermes Agent:

```bash
hermes plugins install jbrck/screaming-frog-agent-skills --no-enable
hermes plugins enable screaming-frog-agent-skills
```

Cursor loads Agent Plugins packages. Install from the Customize page, or clone the repo into `~/.cursor/plugins/local/screaming-frog-agent-skills` to load it locally.

Plugin loaders may prefix skill names with the plugin name (for example `screaming-frog-agent-skills:screaming-frog`). Cross-references in `related_skills` use the bare skill name.

### As plain skills

For any agent that reads `SKILL.md` folders. Symlinks keep the skills current with `git pull`:

```bash
git clone https://github.com/jbrck/screaming-frog-agent-skills.git ~/screaming-frog-agent-skills
mkdir -p ~/.agents/skills
ln -s ~/screaming-frog-agent-skills/skills/* ~/.agents/skills/
```

| Agent | Skills folder |
|---|---|
| Codex | `~/.agents/skills/` |
| Cursor | `~/.agents/skills/`, `~/.cursor/skills/`, or `~/.claude/skills/` |
| Claude Code | `~/.claude/skills/` |
| Hermes Agent | add `~/screaming-frog-agent-skills/skills` to `skills.external_dirs` |
| Anything else | whatever folder it reads skills from, or point it at `skills/` |

## Keeping it current

These commands re-check the official pages the skills rely on and run the tests. Run them before using the skills for client work.

```bash
python3 tools/check_sources.py
python3 tools/check_sources.py --update
python3 tools/validate_skills.py
pytest -q
```

`check_sources.py` prints SAME, CHANGED, MOVED, NEW, ERROR, or MANUAL per source and exits 1 when anything needs a look. For each CHANGED source, re-read the page, fix what the skill no longer gets right, and note it in `CHANGELOG.md`.

## Development

This part is for people changing the skills. These commands install the test tools and check every skill against the repo's rules.

```bash
python3 -m pip install -r requirements-dev.txt
pytest -q
python3 tools/validate_skills.py
```

Rules the validator enforces: `name` matches the folder; `description` starts with "Use when", ends with a period, and is 60 characters or fewer; only Agent Skills spec fields sit at the top level, in block-style YAML; `metadata.author` is `Justin Brock (jbrck)`; `metadata.version` is semver; `license` is MIT; skills sit directly in `skills/<name>/`; `plugin.json` follows Agent Plugins 1.0.0 and `.claude-plugin/plugin.json` matches it; skill text names no agent-specific tools; every skill has a `## Sources` section and only cites ids that exist in `sources/registry.json`; scripts have tests; no machine paths or key-shaped strings. Private strings that must never be published go one regex per line in `.local/forbidden.txt`, which git ignores.

## License

MIT. See `LICENSE`. Sources and trademarks are covered in `NOTICE.md`.
