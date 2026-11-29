# screaming-frog-agent-skills

An unofficial agent skill (`SKILL.md`) for Screaming Frog SEO Spider, for any AI agent that reads `SKILL.md` files or Agent Plugins packages: Claude Code, Codex, Cursor, Hermes Agent, and others. It is the `screaming-frog` tool skill for [aeo-seo](https://github.com/jbrck/aeo-seo): it pulls Screaming Frog SEO Spider data into files the aeo-seo skills read. It works on its own too. Every claim about how Screaming Frog SEO Spider behaves cites Screaming Frog SEO Spider's own documentation, and a checker flags when those pages change.

## Skill

| Skill | Use it when |
|---|---|
| [`screaming-frog`](skills/screaming-frog/SKILL.md) | Crawling a site with Screaming Frog SEO Spider (CLI or MCP) and triaging the export |

The free version crawls up to 500 URLs; a licence removes that limit. The scripts never read or store the licence key, are Python 3 standard library only, and have offline tests next to them.

## How these skills are built

- Every claim about how a search engine, AI system, or vendor behaves cites the page it came from: `[S:<id>]` in the skill, resolved in `sources/registry.json` with the date the page was last checked.
- `tools/check_sources.py` re-fetches every source and flags pages that changed or moved, so the skills are re-read when the documentation they rest on changes.
- Facts about the tool come from the vendor's own documentation, summarized rather than copied.
- The scripts are Python 3 standard library only and have offline tests next to them. They never read or store the licence key, which stays in Screaming Frog's own settings. CI runs the validator (`tools/validate_skills.py`) and the tests on every push.
- The skill and scripts were written for this repository; see [NOTICE.md](NOTICE.md).

## Install

The skills follow the open [Agent Skills](https://agentskills.io/specification) format, one `skills/<name>/SKILL.md` folder each, and the repo root is an [Agent Plugins](https://agent-plugins.org/) 1.0.0 package (`plugin.json`), so any agent that reads either format can use them. Nothing here is tied to one agent.

### As a plugin

Claude Code, from the `aeo-seo` marketplace:

```
/plugin marketplace add jbrck/aeo-seo
/plugin install screaming-frog-agent-skills@aeo-seo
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

```bash
python3 tools/check_sources.py
python3 tools/check_sources.py --update
python3 tools/validate_skills.py
pytest -q
```

`check_sources.py` prints SAME, CHANGED, MOVED, NEW, ERROR, or MANUAL per source and exits 1 when anything needs a look. For each CHANGED source, re-read the page, fix what the skill no longer gets right, and note it in `CHANGELOG.md`.

## Development

```bash
python3 -m pip install -r requirements-dev.txt
pytest -q
python3 tools/validate_skills.py
```

Rules the validator enforces: `name` matches the folder; `description` starts with "Use when", ends with a period, and is 60 characters or fewer; only Agent Skills spec fields sit at the top level, in block-style YAML; `metadata.author` is `Justin Brock (jbrck)`; `metadata.version` is semver; `license` is MIT; skills sit directly in `skills/<name>/`; `plugin.json` follows Agent Plugins 1.0.0 and `.claude-plugin/plugin.json` matches it; skill text names no agent-specific tools; every skill has a `## Sources` section and only cites ids that exist in `sources/registry.json`; scripts have tests; no machine paths or key-shaped strings. Private strings that must never be published go one regex per line in `.local/forbidden.txt`, which git ignores.

## License

MIT. See `LICENSE`. Sources and trademarks are covered in `NOTICE.md`.
