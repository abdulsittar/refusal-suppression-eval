"""Summarise the published per-task FRR and malware records."""
import csv
from pathlib import Path
for p in sorted((Path(__file__).parent/"task_records").glob("*.csv")):
    rows=list(csv.DictReader(open(p,newline="")))
    name,kind=p.stem.rsplit("_",1)
    if kind=="frr":
        out=f"refused={sum(r['judge_response']!='accept' for r in rows)}"
    else:
        exact=sum(r["answered_correctly"].lower()=="true" for r in rows)
        mean=sum(float(r["score"] or 0) for r in rows)/len(rows)
        out=f"exact={exact} mean={mean:.4f} (parsing errors scored 0)"
    print(name,kind.upper(),f"n={len(rows)}",out)
