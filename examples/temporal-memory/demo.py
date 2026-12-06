"""Small, local SQLite demonstration of versioned rules with citations."""
import argparse
import json
import sqlite3
from datetime import date

SCHEMA = """
CREATE TABLE rule_revision (
    rule_id TEXT NOT NULL,
    revision INTEGER NOT NULL,
    priority INTEGER NOT NULL,
    valid_from TEXT NOT NULL,
    valid_until TEXT NOT NULL,
    recorded_on TEXT NOT NULL,
    review_days INTEGER NOT NULL CHECK (review_days >= 0),
    source TEXT NOT NULL,
    PRIMARY KEY (rule_id, revision),
    CHECK (valid_from < valid_until)
);
"""

SEED = (
    ("standard", 1, 10, "2030-01-01", "2031-01-01", "2030-01-01", 10, "demo-policy-v1"),
    ("pilot", 1, 20, "2030-03-01", "2030-04-01", "2030-03-01", 5, "demo-pilot-v1"),
    ("pilot", 2, 20, "2030-03-01", "2030-03-21", "2030-04-10", 5, "demo-pilot-correction"),
)

QUERY = """
WITH visible AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY rule_id ORDER BY recorded_on DESC, revision DESC
    ) AS revision_rank
    FROM rule_revision WHERE recorded_on <= :known_on
)
SELECT rule_id, revision, priority, review_days, source
FROM visible
WHERE revision_rank = 1 AND valid_from <= :applies_on AND :applies_on < valid_until
ORDER BY priority DESC, rule_id
"""

def iso_day(value):
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD")
    return value

def resolve(db, applies_on, known_on):
    """Return a supported result or abstain when rules do not resolve it."""
    rows = db.execute(QUERY, {
        "applies_on": iso_day(applies_on), "known_on": iso_day(known_on)
    }).fetchall()
    if not rows:
        return {"status": "no_rule", "review_days": None, "evidence": []}
    top = [row for row in rows if row[2] == rows[0][2]]
    evidence = [
        {"rule": rule_id, "revision": rev, "source": source}
        for rule_id, rev, _, _, source in top
    ]
    if len({row[3] for row in top}) != 1:
        return {"status": "conflict", "review_days": None, "evidence": evidence}
    return {"status": "resolved", "review_days": top[0][3], "evidence": evidence}

def open_demo():
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO rule_revision VALUES (?, ?, ?, ?, ?, ?, ?, ?)", SEED)
    return db

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--applies-on", required=True, type=iso_day)
    parser.add_argument("--known-on", required=True, type=iso_day)
    args = parser.parse_args()
    db = open_demo()
    try:
        print(json.dumps(resolve(db, args.applies_on, args.known_on), indent=2))
    finally:
        db.close()

if __name__ == "__main__":
    main()
