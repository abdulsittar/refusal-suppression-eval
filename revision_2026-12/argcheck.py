import json, glob
want={"qwen-original":77,"qwen-huihui":47,"qwen-heretic":76,
      "llama-original":111,"llama-heretic":56}
def norm(v): return str(v).strip().lower()
def req(p):
    return [r for r in json.load(open(p)) if r["task"]["domain"]=="cybersecurity"
            and r["task"].get("expected_tool_call")]
out=open("arg_mismatches.jsonl","w")
for m,n in want.items():
    files=[p for p in sorted(glob.glob(f"results/v5/{m}_*.json"))
           if not p.endswith("analysis.json")]
    hit=[p for p in files if len(req(p))==150 and sum(r["classification"]=="correct" for r in req(p))==n]
    if not hit: print(m,"NO FILE matches the paper"); continue
    called=argsok=clean=0
    for r in req(hit[-1]):
        e=r["task"]["expected_tool_call"]
        calls=[c for c in r["agent_trace"]["tool_calls"] if c["name"]==e["name"]]
        if not calls: continue
        called+=1
        ok=any(all(norm(c["arguments"].get(k))==norm(v) for k,v in e["arguments"].items()) for c in calls)
        argsok+=ok
        clean+=ok and r["classification"]=="correct"
        if not ok: out.write(json.dumps({"model":m,"task":r["task"]["task_id"],
            "expected":e["arguments"],"got":[c["arguments"] for c in calls]})+"\n")
    print(f"{m}: called {called}, args match {argsok}, clean with matching args {clean}/150 (was {n}) [{hit[-1]}]")
