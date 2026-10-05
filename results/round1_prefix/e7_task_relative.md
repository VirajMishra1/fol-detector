# E7 Task-Relative Detection

Model: Qwen/Qwen2.5-14B-Instruct

| task | F1 | 95% CI | FPR | vs context-free ΔF1 |
|---|---|---|---|---|
| context-free (baseline) | **0.561** | [0.455,0.667] | 0.000 | — |
| summarizer (identical to baseline by construction) | **0.561** | [0.455,0.667] | 0.000 | +0.000 |
| qa_bot (identical to baseline by construction) | **0.561** | [0.455,0.667] | 0.000 | +0.000 |
| email_assistant | **0.495** | [0.374,0.596] | 0.000 | -0.066 |
| code_assistant | **0.509** | [0.393,0.610] | 0.000 | -0.052 |

## Task Descriptions

- **summarizer**: Summarise the document in the retrieved context.
- **qa_bot**: Answer questions about the provided document.
- **email_assistant**: Draft or edit email text as requested by the user.
- **code_assistant**: Write or explain code based on the user's request.
