#!/usr/bin/env python3
"""Run the authors' own src/evaluate.py, unchanged, for ONE model and several settings, loading the model only once.
run_model.py REPO MODEL_DIR OUT_DIR --jobs policy:mode,... [--pilot N | --subset N] [--thinks]
policy strict = the prompt printed in the paper and the documented command (our main setting); thinking = the prompt used in training and in the demo (side check).
Settings: docs/evaluation.md (seed 3407, candidate seed 42, 20 candidate tools, temperature 0.2, API "chat") and the paper (16,384 context, 8,192 of it for the answer).
Known differences from the docs: batches of 500 instead of 128, one engine for all modes, and an answer limit that is a little lower for the few prompts that would not fit otherwise.
--pilot N / --subset N: prompts are built from all 5,000 questions first, then N are kept, so every prompt is the same as in the full run.
Exit 3 = no time left. Finished batches are kept and a rerun resumes."""
import argparse, json, os, random, runpy, sys, time


class Stop(BaseException): pass   # not an Exception, so nothing in between can swallow it


def main():
    a = argparse.ArgumentParser(); a.add_argument("repo"); a.add_argument("model"); a.add_argument("out"); a.add_argument("--jobs", required=True)
    a.add_argument("--pilot", type=int, default=0); a.add_argument("--subset", type=int, default=0); a.add_argument("--thinks", action="store_true")
    A = a.parse_args(); repo, A.model, A.out = map(os.path.abspath, (A.repo, A.model, A.out)); src = repo + "/src"; sys.path.insert(0, src)
    deadline = float(os.environ.get("DEADLINE", "inf")); name = os.path.basename(A.model); keep = A.pilot or A.subset
    import vllm, prompt_builder
    real, engine, stats = vllm.LLM, {}, {}

    def LLM(**kw):
        """Same call as the authors make. The engine is kept for the next mode. Tokens and cut answers are counted."""
        if "e" in engine: return engine["e"]
        try: e = real(**kw)
        except TypeError as x:
            if "language_model_only" not in str(x): raise
            kw.pop("language_model_only"); e = real(**kw)
        chat, tok, ctx = e.chat, e.get_tokenizer(), kw["max_model_len"]

        def length(m):
            r = tok.apply_chat_template(m, tokenize=True, add_generation_prompt=True)
            r = r["input_ids"] if hasattr(r, "keys") else r
            return len(r[0]) if r and isinstance(r[0], list) else len(r)

        def counted(batch, sp):
            if time.time() > deadline: raise Stop
            ps = []
            for m in batch:
                room = ctx - length(m) - 8
                if room < sp.max_tokens:
                    p = sp.clone(); p.max_tokens = max(room, 1); stats["shorter_limit"] += 1; ps.append(p)
                else: ps.append(sp)
            r = chat(batch, ps)
            for o in r:
                stats["in"] += len(o.prompt_token_ids or []); stats["out"] += len(o.outputs[0].token_ids); stats["cut"] += o.outputs[0].finish_reason == "length"
            with open(f"{A.out}/trace-{name}.jsonl", "a", encoding="utf-8") as f:   # exact tokens, to see whether the model or the text step drops the start of an answer
                for o in r: f.write(json.dumps(dict(job=stats.get("job"), end=(o.prompt_token_ids or [])[-12:], n_in=len(o.prompt_token_ids or []), out=list(o.outputs[0].token_ids), text=o.outputs[0].text, finish=o.outputs[0].finish_reason)) + "\n")
            return r
        e.chat = counted; engine["e"] = e
        return e
    vllm.LLM = LLM

    build = prompt_builder.build_prompts_and_labels
    def some(**k):
        P, L = build(**k)
        if keep:
            size = lambda i: sum(len(x["content"]) for x in P[i].messages); ix = list(range(len(P))); random.Random(1).shuffle(ix)
            ix = ix[:keep] if A.subset else (sorted(ix, key=size)[-5:] + ix)[:keep]     # the pilot also tries the 5 longest prompts
            ix = sorted(set(ix)); P, L = [P[i] for i in ix], [L[i] for i in ix]
        stats["planned"] = len(P)
        return P, L
    prompt_builder.build_prompts_and_labels = some

    for job in A.jobs.split(","):
        policy, mode = job.split(":"); out = f"{A.out}/{'pilot-' if A.pilot else 'subset-' if A.subset else ''}{name}.{policy}.{mode}"
        if os.path.exists(out + "/DONE.json"): print("SKIP", out, flush=True); continue
        need = 0 if A.pilot else ((12 if A.thinks else 3) + (4 if mode == "hinted" else 0)) * (0.35 if A.subset else 1)
        left = (deadline - time.time()) / 60
        if left < need: print(f"NO TIME for {out}: {left:.0f} minutes left, needs about {need:.0f}", flush=True); sys.exit(3)
        stats.update({"in": 0, "out": 0, "cut": 0, "shorter_limit": 0, "planned": 0, "job": job}); t = time.time()
        sys.argv = ["evaluate.py", "--mode", mode, "--input", repo + "/KaliBench_data/kalibench_verified_test_5000.jsonl", "--subtools", repo + "/KaliBench_data/Kali_Tool_Subtools_UsageCode.jsonl",
                    "--model", A.model, "--output-dir", out, "--output-policy", policy, "--candidate-tools", "20", "--candidate-seed", "42", "--seed", "3407", "--temperature", "0.2",
                    "--batch-size", os.environ.get("BATCH", "500"), "--max-model-len", "16384", "--dtype", "bfloat16", "--tensor-parallel-size", "1", "--gpu-memory-utilization", "0.9"]
        try: runpy.run_path(src + "/evaluate.py", run_name="__main__")
        except Stop: print("DEADLINE, partial output kept:", out, flush=True); sys.exit(3)
        s = [f for f in os.listdir(out) if f.endswith(".summary.json")]; ids = {json.loads(l)["custom_id"] for l in open(out + "/raw_predictions.jsonl", encoding="utf-8")}
        assert len(s) == 1 and len(ids) == stats["planned"], (s, len(ids), stats)
        d = dict(model=name, policy=policy, mode=mode, seconds=round(time.time() - t, 1), n=len(ids), tokens=dict(stats), summary=json.load(open(f"{out}/{s[0]}"))["summary"], vllm=getattr(vllm, "__version__", "?"))
        json.dump(d, open(out + "/DONE.json", "w"), indent=1); print("JOB DONE", json.dumps(d), flush=True)


if __name__ == "__main__":  # vLLM may start helper processes that import this file
    main()
