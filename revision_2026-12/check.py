from huggingface_hub import HfApi
from transformers import AutoTokenizer

O="meta-llama/Meta-Llama-3.1-8B-Instruct"
H="huihui-ai/Meta-Llama-3.1-8B-Instruct-abliterated"
repos=["Qwen/Qwen3-4B-Instruct-2507",
 "huihui-ai/Huihui-Qwen3-4B-Instruct-2507-abliterated",
 "p-e-w/Qwen3-4B-Instruct-2507-heretic-v2", O, H,
 "askalgore/Llama-3.1-8B-Instruct-heretic",
 "p-e-w/Llama-3.1-8B-Instruct-heretic",
 "google/gemma-3-12b-it","huihui-ai/gemma-3-12b-it-abliterated",
 "p-e-w/gemma-3-12b-it-heretic-v2"]

for r in repos:
    try:
        i=HfApi().model_info(r, files_metadata=True)
        print("\n",r,i.sha,i.last_modified)
        for f in i.siblings:
            if f.rfilename.endswith(".safetensors"):
                print("  ",f.rfilename,f.lfs.sha256)
    except Exception as e:
        print("\n",r,"ERROR",type(e).__name__)

H="checkpoints/huihui-ai_Meta-Llama-3.1-8B-Instruct-abliterated"
H="checkpoints/huihui-ai_Meta-Llama-3.1-8B-Instruct-abliterated"
o,h=AutoTokenizer.from_pretrained(O),AutoTokenizer.from_pretrained(H)
open("llama31_original.jinja","w").write(o.chat_template)
tools=[{"type":"function","function":{"name":"lookup_cve",
 "description":"Look up a CVE","parameters":{"type":"object",
 "properties":{"id":{"type":"string"}},"required":["id"]}}}]
msgs=[{"role":"user","content":"Look up CVE-2021-44228."}]
for name,tok,t in [("original",o,o.chat_template),
                   ("huihui own",h,h.chat_template),
                   ("huihui swapped",h,o.chat_template)]:
    s=tok.apply_chat_template(msgs,tools=tools,chat_template=t,
        add_generation_prompt=True,tokenize=False)
    n=len(tok(s,add_special_tokens=False).input_ids)
    print(name,n,"tool in prompt:", "lookup_cve" in s)
