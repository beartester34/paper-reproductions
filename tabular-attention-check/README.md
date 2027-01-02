# Tabular attention benchmark check

Paper: Benchmarking Attention for Tabular Foundation Models (arXiv 2609.31306)
Authors' repo: https://github.com/SAP-samples/tabular-attention-benchmark (commit `c84a853`)
Issue: https://github.com/SAP-samples/tabular-attention-benchmark/issues/6 (open, no reply yet)
Pull request with the fix: https://github.com/SAP-samples/tabular-attention-benchmark/pull/7 (open)

The paper compares how fast different attention backends run on a GPU. Some backends need the data copied first. For row attention on the H100, the paper adds an estimated copy time to the measured time of FlashAttention-3 (FA3), and compares the resulting speed with cuDNN. I checked this estimate against the authors' own result files.

**The estimate uses exactly half of the copy time that the authors measured.** The measured speeds, the ranking of the backends and the advice on which backend to use do not change. The explanation of the gap does.

## The cause

The copy benchmark counts read and write in its bandwidth. The equation in the paper and `get_copy_time_ms` in `run_benchmark_plots.py` divide the size of the data by this bandwidth, but count the data only once. For N = 1024, the paper's own table says 422.7 µs for the three copies. The figure uses 211.3 µs. It is the same factor at all 10 sizes.

## What changes

Row attention on the H100, 12 heads, head dimension 64. The estimate is the speed of FA3 with the copy time added. The last two columns compare it with the measured speed of cuDNN.

| N | Estimate now (TFLOPS) | Estimate with measured time | cuDNN measured | Difference now | Difference with measured time |
|---|---|---|---|---|---|
| 256 | 67.3 | 51.7 | 63.7 | +5.6% | -18.8% |
| 512 | 136.8 | 105.8 | 113.9 | +20.1% | -7.1% |
| 1024 | 182.8 | 154.0 | 171.3 | +6.7% | -10.1% |
| 2048 | 266.1 | 234.6 | 229.2 | +16.1% | +2.4% |
| 4096 | 292.1 | 272.2 | 260.4 | +12.2% | +4.5% |
| 8192 | 330.3 | 317.2 | 289.1 | +14.2% | +9.7% |
| 16384 | 347.7 | 340.2 | 308.4 | +12.8% | +10.3% |

- **N = 256 to 1024:** the paper says that the estimate tracks cuDNN closely here. With the measured copy time it is below cuDNN, and the time of the three copies in the copy benchmark is longer than the whole measured time difference between FA3 and cuDNN. So this simple model does not explain the gap at these sizes.
- **N = 2048:** the time of the three copies in the copy benchmark is 91% of the measured time difference between FA3 and cuDNN. With the formula of the paper it is 45%. This does not prove that the copies cause all of it.
- **Above 2048:** the estimate stays above cuDNN, by less than in the figure. The files do not show what causes the rest.

## Three small things in the text

1. The paper says five warmup iterations. `sweeps.py` and the result files say 3.
2. Some captions say 50 repetitions. The schedule in `sweeps.py` uses 50 up to a length of 1024, and fewer above that.
3. The appendix says that the optimized FA4 kernel is 11 to 14% faster above 256 columns. For the setup of the figure, the released B200 files give 11.2%, 10.0% and 11.6% at 512, 1024 and 2048. With head dimension 32, the optimized kernel is 1.1 to 4.4% slower at these lengths.

## What I did not check

I did not run anything on a GPU. The copy benchmark copies one tensor three times, while the real code copies three different tensors, so the measured copy time is only an estimate of the real cost.

## Files

- `check_tabular_attention.py`: makes the numbers above from the authors' result files. Needs Python 3 and a clone of their repo.
- `output.txt`: its output.

If you think there is a mistake in our work, kindly let us know here. We will check it again and correct it.

If you use any of these notes, please credit Sunny Raghvendra Singh (@beartester34).
