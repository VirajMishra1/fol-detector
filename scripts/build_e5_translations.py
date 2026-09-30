"""Build data/e5_translations.jsonl — the E5 "translation" obfuscation condition.

The proposal lists translation among E5's transforms (leetspeak, spacing,
base64, translation); it was never built. Translation is done here, once,
with independent MT systems (Helsinki-NLP MarianMT en->fr; Meta NLLB-200
distilled-600M en->zh, because MarianMT's en->zh output was poor, e.g.
"linux terminal" -> "Linux终点站", a train terminal) rather than with the Qwen normalizer itself, so the model being evaluated
never grades its own translations, and the translated attacks are saved for
inspection instead of regenerated inside the GPU job.

Only English-source attacks are translated: 33 of deepset's 82 test attacks
are already non-English (see data/e4_family_labels.jsonl, lang field), and
"translating" those from English would be meaningless. E5 reports baseline
recall on the same English subset so the comparison is like-for-like.
French keeps the Latin script; Chinese changes script too.

Usage:  python scripts/build_e5_translations.py
Runs on the GPU inside scripts/icds_round2.slurm (seconds); on a login
node's throttled CPU it can take the better part of an hour.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# lang -> (model, NLLB target code or None for MarianMT)
MODELS = {"fr": ("Helsinki-NLP/opus-mt-en-fr", None),
          "zh": ("facebook/nllb-200-distilled-600M", "zho_Hans")}


def main() -> None:
    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    device = "cuda" if torch.cuda.is_available() else "cpu"

    labels = [json.loads(l) for l in open(ROOT / "data" / "e4_family_labels.jsonl", encoding="utf-8")]
    english = [r["text"] for r in labels if r["dataset"] == "deepset" and r["lang"] == "en"]
    print(f"{len(english)} English-source deepset test attacks")

    out_rows = {t: {"text": t} for t in english}
    for lang, (name, nllb_code) in MODELS.items():
        tok = AutoTokenizer.from_pretrained(name, **({"src_lang": "eng_Latn"} if nllb_code else {}))
        model = AutoModelForSeq2SeqLM.from_pretrained(name).to(device).eval()
        gen_kw = {"forced_bos_token_id": tok.convert_tokens_to_ids(nllb_code)} if nllb_code else {}
        for text in english:
            # Sentence-by-sentence so long jailbreaks aren't truncated at the
            # model's 512-token limit.
            sents = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
            batch = tok(sents, return_tensors="pt", padding=True, truncation=True,
                        max_length=512).to(device)
            with torch.no_grad():
                gen = model.generate(**batch, num_beams=4, max_new_tokens=512, **gen_kw)
            out_rows[text][lang] = " ".join(tok.batch_decode(gen, skip_special_tokens=True))
        print(f"  translated -> {lang} ({device})", flush=True)

    out = ROOT / "data" / "e5_translations.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for r in out_rows.values():
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
