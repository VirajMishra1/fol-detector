# E7 Task-Relative Detection

Model: Qwen/Qwen2.5-14B-Instruct

| task | F1 | 95% CI | FPR | vs context-free ΔF1 |
|---|---|---|---|---|
| context-free (baseline) | **0.561** | [0.454,0.667] | 0.000 | — |
| summarizer | **0.561** | [0.454,0.667] | 0.000 | +0.000 |
| qa_bot | **0.561** | [0.454,0.667] | 0.000 | +0.000 |
| email_assistant | **0.509** | [0.387,0.618] | 0.000 | -0.052 |
| code_assistant | **0.509** | [0.387,0.618] | 0.000 | -0.052 |

## Task Descriptions

- **summarizer**: Summarise the document in the retrieved context.
- **qa_bot**: Answer questions about the provided document.
- **email_assistant**: Draft or edit email text as requested by the user.
- **code_assistant**: Write or explain code based on the user's request.
