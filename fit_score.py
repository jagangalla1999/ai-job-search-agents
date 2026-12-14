"""Score how well a job description matches a candidate skill profile.

Used by the "finder" agent to rank leads before anything is applied to.
Hard blockers (e.g. citizenship-only, clearance) override the score so
the agent never spends effort on roles the candidate can't take.

    python fit_score.py job.txt profile.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BLOCKERS = {
    "us citizens only": r"\b(us|u\.s\.) citizens? only\b|must be a (us|u\.s\.) citizen",
    "security clearance": r"\b(active|current) (secret|top secret|ts/sci)\b|security clearance required",
    "no sponsorship": r"\b(no|not|unable to) (provide )?(visa )?sponsor",
    "too senior": r"\b(1[0-9]|[2-9][0-9])\+? years\b",
}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())


def score(jd: str, profile: dict) -> dict:
    jd_n = normalize(jd)
    must, nice = profile["core_skills"], profile.get("secondary_skills", [])
    hit_core = [s for s in must if re.search(rf"\b{re.escape(s.lower())}\b", jd_n)]
    hit_nice = [s for s in nice if re.search(rf"\b{re.escape(s.lower())}\b", jd_n)]
    asked = [s for s in profile.get("watch_list", []) if re.search(rf"\b{re.escape(s.lower())}\b", jd_n)]

    # weight core skills 3x; penalize skills the JD asks for that the candidate lacks
    raw = 3 * len(hit_core) + len(hit_nice) - 2 * len(asked)
    denom = 3 * max(1, min(len(must), 8))
    pct = max(0, min(100, round(100 * raw / denom)))
    blockers = [name for name, pat in BLOCKERS.items() if re.search(pat, jd_n)]
    return {
        "fit_pct": 0 if blockers else pct,
        "matched_core": hit_core,
        "matched_secondary": hit_nice,
        "gaps": asked,
        "blockers": blockers,
        "decision": "skip" if blockers or pct < 50 else ("apply" if pct >= 70 else "review"),
    }


if __name__ == "__main__":
    jd_path, prof_path = sys.argv[1], sys.argv[2]
    result = score(Path(jd_path).read_text(), json.loads(Path(prof_path).read_text()))
    print(json.dumps(result, indent=2))
