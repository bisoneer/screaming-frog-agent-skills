#!/usr/bin/env python3
"""Build, and optionally run, a headless Screaming Frog SEO Spider command. Stdlib only.

Usage:
  python3 sf_cli.py --crawl https://www.example.com/ --out seo/crawls/sf            # print the command
  python3 sf_cli.py --crawl https://www.example.com/ --out seo/crawls/sf --run      # run it, list CSVs
  python3 sf_cli.py --crawl-list urls.txt --out seo/crawls/sf --tabs "Internal:All" --run
  python3 sf_cli.py --load-crawl <database-id|/abs/crawl.dbseospider> --out seo/crawls/sf --run
Options: --config FILE (saved crawl config; licence needed), --bulk "Sub:Export,...",
  --reports "Sub:Report,...", --save-crawl, --project NAME, --task NAME, --binary PATH.
Always headless, CSV, and --timestamped-output, so every run gets its own folder and old
exports never mix with new ones. Paths are made absolute so the Spider finds them from any
working directory.
"""
import argparse
import json
import pathlib
import shlex
import shutil
import subprocess
import sys

LINUX_BINARY = "screamingfrogseospider"
MAC_LAUNCHER = "/Applications/Screaming Frog SEO Spider.app/Contents/MacOS/ScreamingFrogSEOSpiderLauncher"
WINDOWS_BINARY = "ScreamingFrogSEOSpiderCli.exe"
CRAWL_FILE_SUFFIXES = (".seospider", ".dbseospider")


def build_argv(binary, out, crawl=None, crawl_list=None, load_crawl=None, tabs="Internal:All", config=None,
               bulk=None, reports=None, save_crawl=False, project=None, task=None):
    sources = [x for x in (crawl, crawl_list, load_crawl) if x]
    if len(sources) != 1:
        raise ValueError("give exactly one of --crawl, --crawl-list, --load-crawl")
    argv = [binary]
    if crawl:
        if not crawl.startswith(("http://", "https://")):
            raise ValueError("--crawl needs a full http(s) URL")
        argv += ["--crawl", crawl]
    elif crawl_list:
        argv += ["--crawl-list", str(pathlib.Path(crawl_list).resolve())]
    else:
        target = str(pathlib.Path(load_crawl).resolve()) if load_crawl.endswith(CRAWL_FILE_SUFFIXES) else load_crawl
        argv += ["--load-crawl", target]
    argv += ["--headless", "--output-folder", str(pathlib.Path(out).resolve()), "--timestamped-output",
             "--export-format", "csv"]
    if config:
        argv += ["--config", str(pathlib.Path(config).resolve())]
    if tabs:
        argv += ["--export-tabs", tabs]
    if bulk:
        argv += ["--bulk-export", bulk]
    if reports:
        argv += ["--save-report", reports]
    if save_crawl:
        argv.append("--save-crawl")
    if project:
        argv += ["--project-name", project]
    if task:
        argv += ["--task-name", task]
    return argv


def find_binary(override):
    if override:
        return override if pathlib.Path(override).exists() else None
    for name in (LINUX_BINARY, WINDOWS_BINARY):
        found = shutil.which(name)
        if found:
            return found
    return MAC_LAUNCHER if pathlib.Path(MAC_LAUNCHER).exists() else None


def newest_csvs(out):
    out = pathlib.Path(out)
    if not out.is_dir():
        return []
    runs = [d for d in out.iterdir() if d.is_dir()]
    if not runs:
        return sorted(out.glob("*.csv"))
    return sorted(max(runs, key=lambda d: d.stat().st_mtime).glob("*.csv"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--crawl")
    ap.add_argument("--crawl-list")
    ap.add_argument("--load-crawl")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tabs", default="Internal:All")
    ap.add_argument("--config")
    ap.add_argument("--bulk")
    ap.add_argument("--reports")
    ap.add_argument("--save-crawl", action="store_true")
    ap.add_argument("--project")
    ap.add_argument("--task")
    ap.add_argument("--binary")
    ap.add_argument("--run", action="store_true")
    a = ap.parse_args()
    binary = find_binary(a.binary)
    try:
        argv = build_argv(binary or LINUX_BINARY, a.out, crawl=a.crawl, crawl_list=a.crawl_list,
                          load_crawl=a.load_crawl, tabs=a.tabs, config=a.config, bulk=a.bulk, reports=a.reports,
                          save_crawl=a.save_crawl, project=a.project, task=a.task)
    except ValueError as exc:
        sys.exit(str(exc))
    if not a.run:
        print(json.dumps({"binary_found": bool(binary), "argv": argv, "shell": shlex.join(argv)}, indent=2))
        return
    if not binary:
        sys.exit("Screaming Frog SEO Spider not found; install it or pass --binary")
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    code = subprocess.run(argv).returncode
    files = [str(p) for p in newest_csvs(a.out)]
    print(json.dumps({"exit_code": code, "csv_files": files}, indent=2))
    sys.exit(code if code else (0 if files else 1))


if __name__ == "__main__":
    main()
