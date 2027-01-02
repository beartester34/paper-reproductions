"""Recount of the copy overhead in "Benchmarking Attention for Tabular Foundation Models" (arXiv 2609.31306).
Needs Python 3 and a clone of the authors' repo:
    git clone https://github.com/SAP-samples/tabular-attention-benchmark
    git -C tabular-attention-benchmark checkout c84a853
    python3 check_tabular_attention.py tabular-attention-benchmark"""
import glob, json, os, re, sys

if len(sys.argv) != 2:
    sys.exit(__doc__)
REPO = sys.argv[1]
H, D, BATCH_EFF = 12, 64, 64  # heads, head dimension, tables x columns


def load(path):
    with open(os.path.join(REPO, path)) as f:
        return json.load(f)


def results(path):
    return {r["seq_len"]: r for r in load(path)["results"] if "error" not in r}


copies = {e["rows"]: e for e in load("results/copy_bandwidth.json")["triple_copy"]}
fa3 = results("results/NVIDIA_H100_NVL/bfloat16/fa3/H-12_HD-64_row.json")
cudnn = results("results/NVIDIA_H100_NVL/bfloat16/sdpa_cudnn/H-12_HD-64_row.json")

print("1. Copy time of Q, K and V: formula of the paper against the measured time")
used = {}
for n, e in sorted(copies.items()):
    used[n] = 3 * BATCH_EFF * H * n * D * 2 / (e["bandwidth_gb_s"] * 1e9) * 1000
    print(f"   N={n:6}  formula {used[n]:7.4f} ms  measured {e['mean_time_ms']:7.4f} ms  ratio {used[n] / e['mean_time_ms']:.4f}")

print("\n2. Estimated line of the roofline figure against measured cuDNN (H100, row attention)")
print("        N  estimate now  with measured time  cuDNN   now    with measured time  copies / time gap: now, measured")
for n in (256, 512, 1024, 2048, 4096, 8192, 16384):
    flops = 4 * BATCH_EFF * H * n * n * D
    t_fa3, t_cudnn, tflops = fa3[n]["fwd_time_ms"], cudnn[n]["fwd_time_ms"], cudnn[n]["fwd_tflops"]
    measured = copies[n]["mean_time_ms"]
    now, fixed = (flops / ((t_fa3 + t) / 1000) / 1e12 for t in (used[n], measured))
    gap = t_cudnn - t_fa3
    print(f"   {n:6}  {now:12.1f}  {fixed:18.1f}  {tflops:5.1f}  {100 * (now / tflops - 1):+5.1f}%  {100 * (fixed / tflops - 1):+17.1f}%"
          f"  {100 * used[n] / gap:21.0f}%, {100 * measured / gap:.0f}%")

print("\n3. Optimized FA4 kernel against FA4, B200, column attention, 512 / 1024 / 2048 columns")
for path in sorted(glob.glob(os.path.join(REPO, "results/NVIDIA_B200/bfloat16/fa4_optim/*_col.json"))):
    name = os.path.basename(path)
    base, optim = (results(f"results/NVIDIA_B200/bfloat16/{k}/{name}") for k in ("fa4", "fa4_optim"))
    gains = [100 * (optim[n]["fwd_tflops"] / base[n]["fwd_tflops"] - 1) for n in (512, 1024, 2048)]
    print(f"   {name[:-9]:12} " + " ".join(f"{g:+6.1f}%" for g in gains))

with open(os.path.join(REPO, "sweeps.py")) as f:
    text = f.read()
print("\n4. Settings in sweeps.py")
print("   warmup:", re.search(r"^WARMUP = (\d+)", text, re.M)[1])
print("   repetitions (up to this length, repetitions):", re.findall(r"^\s+\((\d+), (\d+)\),", text, re.M)[:3])
