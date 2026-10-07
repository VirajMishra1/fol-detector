Subject: Thesis update (Oct 7): PromptSleuth-Bench permission, E6b Mode B, one scope question

Dear Dr. Saha,

A short update and one decision I need from you.

1. PromptSleuth-Bench: Prof. Gu has given permission to use the benchmark.
   The head-to-head run (Easy, Medium and the full Hard set; our method,
   all baselines and our PromptSleuth port) is running now, and I will add
   it to the thesis this week.

2. E6b Mode B (agentic attacker, 200 queries per detector): with the full
   budget, llm_lf is evaded on 23/50 seeds and ProtectAI on 0/50. Prompt
   Guard's result in that run (1/50) was not valid, because the attacker
   spent most of its budget on character-spacing rewrites, which our
   protocol excludes. A corrected rerun is in progress, and I will report
   that run as the Mode B result.

3. Scope question. The adaptive results show that the attacks that get past
   llm_lf still have to change what the protected model writes. I would like
   to test one extension: a typed check on the model's response, using the
   same predicate vocabulary as llm_lf. The checker never sees the untrusted
   input. Every claim must quote the response, and the method reports
   whether an attack was only attempted or actually succeeded. I wrote the
   design, with fixed success criteria, before running it
   (docs/proposal-intent-effect.md). It would be one separate section, with
   adaptive runs on Oct 9-11 and a freeze on Oct 13, and it would not delay
   the Oct 20 draft. If you prefer that I stay with the current core, it
   will go into Future Work instead.

May I go ahead with item 3?

Best regards,
Viraj
