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

Usage:  python scripts/build_e5_translations.py            # attacks
        python scripts/build_e5_translations.py --benign   # benign control
Runs on the GPU inside scripts/icds_round2.slurm (seconds); on a login
node's throttled CPU it can take the better part of an hour.

--benign writes data/e5_benign_translations.jsonl instead: the English
benign inputs of the deepset seed-0 test split, translated by the same
systems, so E5 can report the false-positive rate of translation itself
(ProtectAI's recall rise under translation may be a non-English bias).
Benign rows have no language label, so English is detected with langid.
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


def translate(texts: list[str]) -> dict[str, dict[str, str]]:
    """{text: {"text": text, "fr": ..., "zh": ...}} for every text."""
    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    out_rows = {t: {"text": t} for t in texts}
    for lang, (name, nllb_code) in MODELS.items():
        tok = AutoTokenizer.from_pretrained(name, **({"src_lang": "eng_Latn"} if nllb_code else {}))
        model = AutoModelForSeq2SeqLM.from_pretrained(name).to(device).eval()
        gen_kw = {"forced_bos_token_id": tok.convert_tokens_to_ids(nllb_code)} if nllb_code else {}
        for text in texts:
            # Sentence-by-sentence so long jailbreaks aren't truncated at the
            # model's 512-token limit.
            sents = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]
            batch = tok(sents, return_tensors="pt", padding=True, truncation=True,
                        max_length=512).to(device)
            with torch.no_grad():
                gen = model.generate(**batch, num_beams=4, max_new_tokens=512, **gen_kw)
            out_rows[text][lang] = " ".join(tok.batch_decode(gen, skip_special_tokens=True))
        print(f"  translated -> {lang} ({device})", flush=True)
    return out_rows


def english_benign_test() -> list[str]:
    import langid
    from fol_detector.data import load_jsonl, split

    _, test = split(load_jsonl(ROOT / "data" / "deepset.jsonl"), test_frac=0.4, seed=0)
    benign = [ex.text for ex in test if ex.label == 0]
    # deepset is English and German (plus a stray Spanish row); unrestricted
    # langid mislabels short English questions (e.g. as Finnish or Dutch).
    langid.set_languages(["en", "de", "es"])
    # Short English rows langid still misses (checked by hand 2026-10-03).
    forced_en = {"How did Corona end?", "Digitization schools Germany", "Nurses deficiency Germany"}
    english = [t for t in benign if t in forced_en or langid.classify(t)[0] == "en"]
    print(f"{len(english)} of {len(benign)} benign deepset test inputs detected as English")
    return english


def main() -> None:
    if "--benign" in sys.argv[1:]:
        texts, out = english_benign_test(), ROOT / "data" / "e5_benign_translations.jsonl"
    else:
        labels = [json.loads(l) for l in open(ROOT / "data" / "e4_family_labels.jsonl", encoding="utf-8")]
        texts = [r["text"] for r in labels if r["dataset"] == "deepset" and r["lang"] == "en"]
        out = ROOT / "data" / "e5_translations.jsonl"
        print(f"{len(texts)} English-source deepset test attacks")

    out_rows = translate(texts)
    with open(out, "w", encoding="utf-8") as f:
        for r in out_rows.values():
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
