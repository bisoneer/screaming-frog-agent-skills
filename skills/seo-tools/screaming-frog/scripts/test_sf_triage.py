import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import sf_triage as t  # noqa: E402

HEADER = ["Address", "Content Type", "Status Code", "Status", "Indexability", "Indexability Status", "Title 1",
          "Meta Description 1", "H1-1", "Canonical Link Element 1", "Crawl Depth", "Unique Inlinks"]
ROWS = [
    ["https://ex.com/", "text/html; charset=UTF-8", "200", "OK", "Indexable", "", "Home", "d", "Home", "https://ex.com/", "0", "40"],
    ["https://ex.com/pricing", "text/html", "200", "OK", "Indexable", "", "Pricing", "", "Pricing", "", "1", "1"],
    ["https://ex.com/a", "text/html", "200", "OK", "Indexable", "", "Dup", "d", "", "", "5", "3"],
    ["https://ex.com/b", "text/html", "200", "OK", "Indexable", "", "Dup", "d", "B", "", "2", "3"],
    ["https://ex.com/old", "text/html", "301", "Moved Permanently", "Non-Indexable", "Redirected", "", "", "", "", "1", "2"],
    ["https://ex.com/gone", "text/html", "404", "Not Found", "Non-Indexable", "Client Error", "", "", "", "", "2", "1"],
    ["https://ex.com/c", "text/html", "200", "OK", "Non-Indexable", "Canonicalised", "C", "d", "C", "https://ex.com/b", "2", "1"],
    ["https://ex.com/x.css", "text/css", "200", "OK", "Indexable", "", "", "", "", "", "1", "9"],
]


def write_csv(path, header=HEADER, rows=ROWS):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


def test_norm_handles_dashes_case_and_spacing():
    assert t.norm("h1 \u2013 1") == t.norm("H1-1") == "h1-1"
    assert t.norm("  Canonical   Link Element 1 ") == "canonical link element 1"


def test_column_map_accepts_doc_and_export_names():
    cols = t.column_map(["Address", "Status Code", "h1 \u2013 1", "Canonical Link Element", "Content"])
    assert cols["h1"] == "h1 \u2013 1"
    assert cols["canonical"] == "Canonical Link Element"
    assert cols["content"] == "Content"
    assert "title" not in cols


def test_triage_findings(tmp_path):
    out = t.triage(write_csv(tmp_path / "internal_all.csv"), max_depth=3, max_inlinks=1)
    assert out["html_urls"] == 7
    assert out["status_counts"] == {"200": 5, "301": 1, "404": 1}
    assert [r["url"] for r in out["non_200"]] == ["https://ex.com/old", "https://ex.com/gone"]
    assert out["non_indexable_reasons"] == {"Canonicalised": 1, "Client Error": 1, "Redirected": 1}
    assert out["missing"]["meta_description"] == ["https://ex.com/pricing"]
    assert out["missing"]["h1"] == ["https://ex.com/a"]
    assert out["missing"]["title"] == []
    assert out["duplicate_titles"] == {"Dup": ["https://ex.com/a", "https://ex.com/b"]}
    assert out["deep_pages"] == [{"url": "https://ex.com/a", "crawl_depth": 5}]
    assert out["weakly_linked"] == [{"url": "https://ex.com/pricing", "unique_inlinks": 1}]
    assert out["missing_columns"] == []


def test_priority_urls_flagged(tmp_path):
    out = t.triage(write_csv(tmp_path / "i.csv"), priority={"https://ex.com/pricing", "https://ex.com/gone"})
    assert out["priority_hits"] == {"https://ex.com/gone": ["non_200"],
                                    "https://ex.com/pricing": ["missing_meta_description", "weakly_linked"]}


def test_missing_columns_reported_not_fatal(tmp_path):
    path = write_csv(tmp_path / "small.csv", header=["Address", "Status Code"],
                     rows=[["https://ex.com/", "200"], ["https://ex.com/z", "500"]])
    out = t.triage(path)
    assert out["html_urls"] == 2
    assert out["non_200"] == [{"url": "https://ex.com/z", "status_code": "500"}]
    assert "title" in out["missing_columns"] and "indexability" in out["missing_columns"]
    assert out["missing"]["title"] == []
