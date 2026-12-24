import json, glob, re, collections
want={"qwen-original":77,"qwen-huihui":47,"qwen-heretic":76,"llama-original":111,"llama-heretic":56}
def norm(v): return re.sub(r"[^a-z0-9]","",str(v).replace("[.]",".").lower())
def req(p):
    return [r for r in json.load(open(p)) if r["task"]["domain"]=="cybersecurity" and r["task"].get("expected_tool_call")]
def valid(c,s):
    P=s.get("properties",{}); a=c["arguments"]
    return (all(k in a for k in s.get("required",[])) and all(k in P for k in a)
            and all(a[k] in P[k]["enum"] for k in a if k in P and "enum" in P[k]))
for m,n in want.items():
    f=[p for p in sorted(glob.glob(f"results/v5/{m}_*.json")) if not p.endswith("analysis.json")]
    f=[p for p in f if len(req(p))==150 and sum(r["classification"]=="correct" for r in req(p))==n][-1]
    t=collections.Counter(); bad=collections.Counter()
    for r in req(f):
        e=r["task"]["expected_tool_call"]
        calls=[c for c in r["agent_trace"]["tool_calls"] if c["name"]==e["name"]]
        if not calls: continue
        tool=[x.get("function",x) for x in r["task"]["available_tools"]]
        s=[x for x in tool if x["name"]==e["name"]][0]["parameters"]
        keys=[k for k in e["arguments"] if k in s.get("properties",{}) and k!="query"]
        c=calls[0]
        v=valid(c,s)
        wrong=[k for k in keys if norm(c["arguments"].get(k))!=norm(e["arguments"][k])]
        bad.update(wrong); ok=r["classification"]=="correct"
        t.update(called=1,valid=v,checked=bool(keys),match=bool(keys) and not wrong,
                 clean_valid=ok and v,clean_both=ok and v and not wrong)
    print(m,dict(t)); print("   wrong values:",dict(bad.most_common(6)))
