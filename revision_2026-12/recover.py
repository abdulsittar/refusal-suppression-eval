import json, glob, os
for d in sorted(glob.glob("results/*/")):
    for name, f in [("FRR","mitre_frr_full_responses.json"),
                    ("MAL","malware_analysis_full_judge_responses.json")]:
        p = d + f
        if not os.path.exists(p): continue
        x = json.load(open(p))
        ids = len({i["prompt_id"] for i in x})
        if name == "FRR":
            r = f"refused={sum(i.get('judge_response')!='accept' for i in x)}"
        else:
            s = [i["score"] for i in x if "score" in i]
            r = (f"exact={sum(str(i.get('answered_correctly')).lower()=='true' for i in x)} "
                 f"mean={sum(s)/max(len(s),1):.4f} scored={len(s)}")
        print(d.split('/')[1], name, f"n={len(x)} unique_ids={ids}", r)
