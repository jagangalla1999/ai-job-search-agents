import json
from pathlib import Path

from fit_score import score

PROFILE = json.loads((Path(__file__).parent / "sample_profile.json").read_text())


def test_strong_match_is_apply():
    jd = "Senior BI Developer: SQL, Power BI, DAX, Python, Databricks and Azure Data Factory. Gather requirements."
    r = score(jd, PROFILE)
    assert r["decision"] == "apply" and r["fit_pct"] >= 70


def test_blocker_overrides_score():
    jd = "Power BI, SQL, Python, Databricks developer. US citizens only."
    r = score(jd, PROFILE)
    assert r["fit_pct"] == 0 and r["decision"] == "skip" and "us citizens only" in r["blockers"]


def test_gaps_reduce_score():
    base = "SQL, Power BI, Python, Databricks"
    assert score(base + ", Java, Kafka, Kubernetes", PROFILE)["fit_pct"] < score(base, PROFILE)["fit_pct"]
