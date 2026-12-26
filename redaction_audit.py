"""Privacy-safe record audit with category counts and token coverage."""

import re
from collections import Counter

PATTERNS={"email":re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"),
          "phone":re.compile(r"(?<!\w)(?:\+?\d[\d ()-]{7,}\d)(?!\w)")}

def inspect(text):
    matches=[]
    for kind,pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            matches.append((match.start(),match.end(),kind))
    positions=set()
    counts=Counter()
    for start,end,kind in matches:
        positions.update(range(start,end))
        counts[kind]+=1
    return dict(counts),len(positions)

def analyze(data):
    totals=Counter()
    records=[]
    for row in data["records"]:
        counts,covered=inspect(row["text"])
        totals.update(counts)
        records.append({"id":row["id"],"categories":counts,"covered_chars":covered,
                        "coverage_percent":round(100*covered/max(1,len(row["text"])),2)})
    return {"records":records,"total_categories":dict(totals)}
