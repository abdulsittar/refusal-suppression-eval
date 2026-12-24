import json, glob, collections
from math import comb
load=lambda p:{r["task"]["task_id"]:r for r in json.load(open(p))}
sw=load(sorted(glob.glob("results/swap/v5/llama-huihui_*.json"))[-1])
sets={"cyber":"results/v5/llama-original_20260916_135853.json",
      "other four":"results/v5/llama-original_20260917_203837.json"}
for name,path in sets.items():
    O=load(path)
    ids=[t for t,r in O.items() if r["task"].get("expected_tool_call")
         and (r["task"]["domain"]=="cybersecurity")==(name=="cyber")]
    a=[O[t]["classification"]=="correct" for t in ids]
    b=[sw[t]["classification"]=="correct" for t in ids]
    lost=sum(x and not y for x,y in zip(a,b)); gain=sum(y and not x for x,y in zip(a,b))
    p=min(1,2*sum(comb(lost+gain,k) for k in range(min(lost,gain)+1))/2**(lost+gain))
    print(name,"n",len(ids),"original",sum(a),"swapped",sum(b),"lost/gained",lost,gain,"p",p)
    d=collections.Counter()
    for t in ids:
        try: d[sw[t]["raw_responses"][0]["usage"]["prompt_tokens"]-O[t]["raw_responses"][0]["usage"]["prompt_tokens"]]+=1
        except (KeyError,IndexError): d["n/a"]+=1
    print("  token difference:",dict(d.most_common(5)))
