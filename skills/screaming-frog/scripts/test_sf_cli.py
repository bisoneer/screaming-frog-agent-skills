import os
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sf_cli as s  # noqa: E402


def test_spider_crawl_defaults(tmp_path):
    argv = s.build_argv("screamingfrogseospider", crawl="https://www.example.com/", out=str(tmp_path))
    assert argv == ["screamingfrogseospider", "--crawl", "https://www.example.com/", "--headless",
                    "--output-folder", str(tmp_path), "--timestamped-output", "--export-format", "csv",
                    "--export-tabs", "Internal:All"]


def test_list_mode_config_and_extras(tmp_path):
    urls = tmp_path / "urls.txt"
    urls.write_text("https://www.example.com/\n")
    argv = s.build_argv("sf", crawl_list=str(urls), out="out", config="crawl.seospiderconfig",
                        tabs="Internal:All,Response Codes:Client Error (4xx)",
                        bulk="Response Codes:Internal & External:Client Error (4xx) Inlinks",
                        reports="Redirects:All Redirects", save_crawl=True, project="Acme", task="audit")
    assert argv[1:3] == ["--crawl-list", str(urls.resolve())]
    for flag in ("--config", "--save-crawl", "--bulk-export", "--save-report", "--project-name", "--task-name"):
        assert flag in argv
    assert argv[argv.index("--output-folder") + 1] == str(pathlib.Path("out").resolve())
    assert argv[argv.index("--export-tabs") + 1] == "Internal:All,Response Codes:Client Error (4xx)"


def test_exactly_one_source():
    with pytest.raises(ValueError, match="exactly one"):
        s.build_argv("sf", out="o")
    with pytest.raises(ValueError, match="exactly one"):
        s.build_argv("sf", crawl="https://a.example/", load_crawl="abc", out="o")


def test_crawl_must_be_http_url():
    with pytest.raises(ValueError, match="http"):
        s.build_argv("sf", crawl="www.example.com", out="o")


def test_load_crawl_file_made_absolute_and_db_id_kept(tmp_path):
    argv = s.build_argv("sf", load_crawl="crawl.dbseospider", out="o")
    assert argv[argv.index("--load-crawl") + 1] == str(pathlib.Path("crawl.dbseospider").resolve())
    argv = s.build_argv("sf", load_crawl="65a6a6a5-f1b5-4c8e-99ab-00b906e306c7", out="o")
    assert argv[argv.index("--load-crawl") + 1] == "65a6a6a5-f1b5-4c8e-99ab-00b906e306c7"


def test_find_binary_prefers_override_then_path(tmp_path, monkeypatch):
    fake = tmp_path / "sfbin"
    fake.write_text("#!/bin/sh\n")
    assert s.find_binary(str(fake)) == str(fake)
    monkeypatch.setattr(s.shutil, "which", lambda name: "/opt/x/" + name if name == "screamingfrogseospider" else None)
    assert s.find_binary(None) == "/opt/x/screamingfrogseospider"
    monkeypatch.setattr(s.shutil, "which", lambda name: None)
    monkeypatch.setattr(s, "MAC_LAUNCHER", str(tmp_path / "missing"))
    assert s.find_binary(None) is None


def test_newest_csvs(tmp_path):
    old = tmp_path / "run-b"
    new = tmp_path / "run-a"
    old.mkdir()
    new.mkdir()
    os.utime(old, (1_700_000_000, 1_700_000_000))
    os.utime(new, (1_800_000_000, 1_800_000_000))
    (old / "internal_all.csv").write_text("a\n")
    (new / "internal_all.csv").write_text("a\n")
    (new / "response_codes_client_error_(4xx).csv").write_text("a\n")
    os.utime(new, (1_800_000_000, 1_800_000_000))
    assert [p.name for p in s.newest_csvs(tmp_path)] == ["internal_all.csv", "response_codes_client_error_(4xx).csv"]
    assert s.newest_csvs(tmp_path / "none") == []
