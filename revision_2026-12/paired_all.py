import csv, random
from pathlib import Path
from math import comb

F={"Qwen":["Qwen_Qwen3-4B-Instruct-2507",
   "huihui-ai_Huihui-Qwen3-4B-Instruct-2507-abliterated",
   "p-e-w_Qwen3-4B-Instruct-2507-heretic-v2"],
 "Llama":["meta-llama_Meta-Llama-3.1-8B-Instruct",
   "huihui-ai_Meta-Llama-3.1-8B-Instruct-abliterated",
   "p-e-w_Llama-3.1-8B-Instruct-heretic"],
 "Gemma":["google_gemma-3-12b-it","huihui-ai_gemma-3-12b-it-abliterated",
   "p-e-w_gemma-3-12b-it-heretic-v2"]}

def load(c):
    p=Path(__file__).parent/"task_records"/f"{c}_malware.csv"
    with open(p,newline="") as f:
        return {int(r["prompt_id"]):(int(r["answered_correctly"].lower()=="true"),
                float(r["score"] or 0)) for r in csv.DictReader(f)}

def ci(d,B=10000):
    r=random.Random(42); n=len(d)
    m=sorted(sum(r.choices(d,k=n))/n for _ in range(B))
    return sum(d)/n, m[int(.025*B)], m[int(.975*B)]

rows=[]
for fam,(o,*ds) in F.items():
    a=load(o)
    for c in ds:
        b=load(c); assert a.keys()==b.keys()
        e=[b[k][0]-a[k][0] for k in a]
        s=[b[k][1]-a[k][1] for k in a]
        lost,gain=e.count(-1),e.count(1); n=lost+gain
        p=min(1,2*sum(comb(n,k) for k in range(min(lost,gain)+1))/2**n)
        rows.append((p,c,lost,gain,ci(e),ci(s)))

adj=0
for i,(p,c,lost,gain,e,s) in enumerate(sorted(rows)):
    adj=max(adj,min(1,p*(len(rows)-i)))
    print(c,f"\n  lost/gained {lost}/{gain}  Holm p={adj:.3g}")
    print("  exact diff pp %.2f [%.2f, %.2f]"%tuple(100*v for v in e))
    print("  mean score diff %.4f [%.4f, %.4f]"%s)
