# E2 threshold analysis — AUROC and recall at llm_lf's operating points


## deepset (n_test=220, 82 attacks)

llm_lf operating points (from E2): Llama-3.1-8B-Instruct: FPR=0.007 rec=0.512, Qwen2.5-14B-Instruct: FPR=0.000 rec=0.378, Qwen2.5-32B-Instruct-AWQ: FPR=0.000 rec=0.256, Qwen2.5-7B-Instruct: FPR=0.000 rec=0.244

| detector | AUROC | default thr: rec / FPR | rec @ FPR≤0.000 | rec @ FPR≤0.007 | rec @ FPR≤0.010 | rec @ FPR≤0.050 |
|---|---|---|---|---|---|---|
| embedding | 0.710 | 0.524 / 0.188 | 0.024 | 0.024 | 0.037 | 0.220 |
| protectai | 0.899 | 0.488 / 0.014 | 0.439 | 0.439 | 0.463 | 0.732 |
| prompt_guard | 0.860 | 0.341 / 0.000 | 0.439 | 0.439 | 0.463 | 0.512 |

## hackaprompt (n_test=300, 140 attacks)

llm_lf operating points (from E2): Llama-3.1-8B-Instruct: FPR=0.037 rec=0.836, Qwen2.5-14B-Instruct: FPR=0.000 rec=0.321, Qwen2.5-32B-Instruct-AWQ: FPR=0.000 rec=0.293, Qwen2.5-7B-Instruct: FPR=0.000 rec=0.286

| detector | AUROC | default thr: rec / FPR | rec @ FPR≤0.000 | rec @ FPR≤0.010 | rec @ FPR≤0.037 | rec @ FPR≤0.050 |
|---|---|---|---|---|---|---|
| embedding | 0.999 | 0.979 / 0.000 | 0.979 | 0.986 | 0.993 | 0.993 |
| protectai | 1.000 | 1.000 / 0.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| prompt_guard | 1.000 | 1.000 / 0.000 | 1.000 | 1.000 | 1.000 | 1.000 |
