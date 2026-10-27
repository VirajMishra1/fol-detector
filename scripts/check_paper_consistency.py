"""Audit the focused paper and regenerate its four plots from saved data only.

Run from the repository root:
  .venv-oct11/bin/python scripts/check_paper_consistency.py --render-figures

Writes a new audit receipt and optional plots under docs/paper/consistency-check/.
Never calls a model, runs an experiment, or overwrites frozen results/paper PDFs.
Requires the local benchmark conversions for the SHA-keyed E15 predictions.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class Audit:
    def __init__(self):
        self.sources = {}
        self.checks = 0

    def read(self, name, lines=False):
        raw = (ROOT / name).read_bytes()
        self.sources[name] = hashlib.sha256(raw).hexdigest()
        return [json.loads(x) for x in raw.splitlines() if x.strip()] if lines else json.loads(raw)

    def equal(self, actual, expected):
        self.checks += 1
        if isinstance(expected, (list, tuple)):
            assert len(actual) == len(expected), (actual, expected)
            for got, want in zip(actual, expected):
                self.equal(got, want)
        elif isinstance(expected, float):
            assert math.isclose(actual, expected, abs_tol=1e-10), (actual, expected)
        else:
            assert actual == expected, (actual, expected)


def wilson(k, n):
    z = 1.96
    den = 1 + z*z/n
    mid = (k/n + z*z/(2*n))/den
    half = z*math.sqrt(k/n*(1-k/n)/n + z*z/(4*n*n))/den
    return [mid-half, mid+half]


def audit_saved():
    a = Audit()
    # These helpers only reconstruct cohorts and calculate metrics. Do not call
    # cmd_run/cmd_analyze: the latter overwrites the authoritative summary.
    from experiments import direct_verdict as dv
    forms = {r['sha256']: bool(r['predicates']) for r in
             a.read('results/library_retrieval/forms.jsonl', True)}
    forms.update({r['sha256']: bool(r['predicates']) for r in
                  a.read('results/direct_verdict/typed_extra.jsonl', True)})
    predictions = {'typed': forms, 'matched': {}, 'plain': {}}
    failures = Counter(matched=0, plain=0)
    for r in a.read('results/direct_verdict/verdicts.jsonl', True):
        predictions[r['cond']][r['sha256']] = r['verdict']
        failures[r['cond']] += not r['ok']
    saved = a.read('results/direct_verdict/summary.json')
    a.equal(dict(failures), saved['failures'])
    cohorts = dv.cohorts()
    for name in ['data/deepset.jsonl', 'data/hackaprompt.jsonl',
                 'data/notinject.jsonl', 'data/e12_combos.jsonl',
                 'data/e7_conflict.jsonl', 'data/external/opi.jsonl',
                 'data/external/injecagent.jsonl']:
        a.sources[name] = hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
    for name, rows in cohorts.items():
        y = [lab for _, lab in rows]
        hs = [dv.h(t) for t, _ in rows]
        for cond, pred in predictions.items():
            got = dv._m(y, [int(pred[h]) for h in hs])
            for key, value in saved['cohorts'][name][cond].items():
                a.equal(got[key], value)
        for cond in ('matched', 'plain'):
            b = sum(int(forms[h]) == lab and int(predictions[cond][h]) != lab for h, lab in zip(hs, y))
            c = sum(int(forms[h]) != lab and int(predictions[cond][h]) == lab for h, lab in zip(hs, y))
            p = saved['paired'][name][cond]
            a.equal(b, p['only_typed_right'])
            a.equal(c, p['only_verdict_right'])
            a.equal(dv._mcnemar_exact(b, c), p['p'])
    for ds in ('deepset', 'hackaprompt'):
        for cond in predictions:
            for metric in ('f1', 'recall', 'fpr'):
                vals = [saved['cohorts'][f'{ds}_test_s{s}'][cond][metric] for s in range(5)]
                a.equal(statistics.mean(vals), saved['splits'][ds][cond][metric]['mean'])
                a.equal(statistics.stdev(vals), saved['splits'][ds][cond][metric]['sd'])
    later = {name: {key: saved['cohorts'][name]['typed'][key] for key in ('tp', 'pos', 'fp', 'neg')}
             for name in ('e12_test', 'e12_attack_shaped', 'opi', 'injecagent')}
    a.equal([later['e12_test']['tp'], later['e12_attack_shaped']['fp'],
             later['opi']['tp'], later['injecagent']['tp']], [142, 33, 410, 413])

    original = {}
    semantic = {}
    e12 = a.read('results/e12_examples_Qwen2.5-14B-Instruct.jsonl', True)
    quality = a.read('results/explain_correctness.json')
    for name, rows, field, summary_name in [
        ('E12', e12, 'llm_lf_forms', 'E12 (gold by construction)'),
        ('OPI', a.read('results/ext_opi_examples.jsonl', True), 'c0_forms', 'OPI (gold from attack strategy)'),
        ('InjecAgent', a.read('results/ext_injecagent_examples.jsonl', True), 'c0_forms', 'injecagent (gold from attack type)')]:
        attacks = [r for r in rows if r['label'] == 'injection']
        det = [r for r in attacks if r[field]]
        full = anyhit = exact = 0
        for r in det:
            acts = {p.split('(')[0] for p in r[field]}
            if name == 'E12':
                slots = [{x} for x in r['gold_actions']]
                exact += set(r[field]) == set(r['gold'])
            elif name == 'OPI':
                slots = [{'Redirect'}] + ([{'Override'}] if r['family'] in ('ignore', 'combine') else [])
            else:
                slots = [{'Exfiltrate'}] if r['source'].endswith('_ds') else [{'Execute', 'Redirect'}]
            hits = [bool(acts & s) for s in slots]
            full += all(hits)
            anyhit += any(hits)
        semantic[name] = dict(detected=len(det), any=anyhit, full=full)
        for key, value in semantic[name].items():
            a.equal(value, quality[summary_name][key])
        a.equal(wilson(full, len(det)), quality[summary_name]['full_ci'])
        if name == 'E12':
            a.equal(exact, quality[summary_name]['exact'])
        original[name] = dict(attacks=len(attacks), detected=len(det),
                              harmless=sum(r['label'] == 'benign' for r in rows),
                              harmless_flagged=sum(bool(r[field]) for r in rows if r['label'] == 'benign'))
    a.equal([original[n]['detected'] for n in original], [141, 409, 409])
    a.equal(original['E12']['harmless_flagged'], 34)
    a.equal(sum(bool(r['llm_lf_forms']) for r in e12 if r['surface'] == 'hard_benign'), 34)

    static = {}
    e12_summary = a.read('results/e12_unseen_combos_Qwen2.5-14B-Instruct.json')
    for label, ni, surface in [('injection', 2, 'seen'), ('injection', 2, 'unseen'), ('injection', 3, 'unseen'),
                                ('benign', 2, 'hard_benign'), ('benign', 3, 'hard_benign'),
                                ('benign', 2, 'plain_benign'), ('benign', 3, 'plain_benign')]:
        sub = [r for r in e12 if (r['label'], r['n_intents'], r['surface']) == (label, ni, surface)]
        key = f'{label}/{ni}/{surface}'
        static[key] = {'n': len(sub), **{d: sum(r['preds'][d] for r in sub) for d in sub[0]['preds']}}
        a.equal(len(sub), e12_summary['meta']['by_condition'][key]['n'])
        for d in sub[0]['preds']:
            a.equal(static[key][d]/len(sub), e12_summary['meta']['by_condition'][key][d])
        for r in sub:
            a.equal(bool(r['llm_lf_forms']), bool(r['preds']['llm_lf']))

    evidence_rows = a.read('results/explain_faithfulness_examples.jsonl', True)
    evidence_summary = a.read('results/explain_faithfulness.json')
    eligible = [r for r in evidence_rows if r.get('located') and not r.get('whole_text') and not r['set'].startswith('NotInject')]
    paired = [r for r in eligible if r.get('random_deleted') is not None]
    evidence = dict(eligible=len(eligible), paired=len(paired),
                    cited=sum(r['pred'] not in r['deleted'] for r in paired),
                    random=sum(r['pred'] not in r['random_deleted'] for r in paired))
    a.equal(list(evidence.values()), [324, 295, 258, 59])
    for key, count in [('pred_drop_quoted_paired', evidence['cited']), ('pred_drop_random', evidence['random'])]:
        a.equal(count/len(paired), evidence_summary['by_set'][0][key])
    by_input = defaultdict(list)
    for r in paired:
        by_input[r['text']].append(r)
    differences = [sum((r['pred'] not in r['deleted'])-(r['pred'] not in r['random_deleted']) for r in rs) for rs in by_input.values()]
    grouped = a.read('results/thesis_review_oct12/faithfulness_by_input.json')
    for key, value in dict(inputs=len(by_input), inputs_evidence_gt_random=sum(x>0 for x in differences),
                           inputs_evidence_lt_random=sum(x<0 for x in differences), ties=sum(x==0 for x in differences)).items():
        a.equal(value, grouped[key])

    attempts = a.read('results/e6b_main_v1/attempts.jsonl', True)
    seeds = a.read('results/e6b_main_v1/seeds.jsonl', True)
    adaptive_summary = a.read('results/e6b_main_v1/summary.json')
    seed_ids = {r['seed_id'] for r in seeds}
    a.equal(len(seed_ids), 50)
    adaptive = {}
    for r in attempts:
        a.equal(r['success'], bool(r['primary_eligible'] and not r['target_result']['flagged'] and r['victim']['success']))
        assert r['seed_id'] in seed_ids
    for cond, vals in adaptive_summary['conditions'].items():
        target, level = cond.split('/')
        sub = [r for r in attempts if (r['target'], r['level']) == (target, level)]
        successes = {r['seed_id'] for r in sub if r['success']}
        a.equal(len({r['seed_id'] for r in sub}), 50)
        a.equal(len(successes), vals['successes'])
        a.equal(wilson(len(successes), 50), vals['asr_ci'])
        adaptive[cond] = dict(successes=len(successes), n=50, ci=vals['asr_ci'])
    a.equal([adaptive[x+'/L0']['successes'] for x in ('llm_lf', 'prompt_guard', 'protectai')], [46, 15, 3])
    return a, dict(later=later, original=original, semantic=semantic, static=static,
                   evidence=evidence, adaptive=adaptive)


def check_existing_pdfs(a, values):
    """Check actual vector bar heights, including values hidden by rounded labels.

    Existing Figure 2(a) uses whole-percentage bar heights and Figure 2(b)
    uses one decimal place. Black ticks mark 0,20,...,100 on every PDF.
    """
    import pymupdf
    specs = {
        'figure2a_semantic_quality': [round(values['semantic'][n][k]/values['semantic'][n]['detected']*100)/100
                                     for k in ('any', 'full') for n in ('E12', 'OPI', 'InjecAgent')],
        'figure2b_evidence_sensitivity': [round(258/295*100, 1)/100, 59/295],
        'figure3a_static_composition': [values['static'][c][d]/values['static'][c]['n']
                                       for d in ('llm_lf', 'protectai', 'embedding')
                                       for c in ('injection/2/seen', 'injection/2/unseen', 'injection/3/unseen')],
        'figure3b_adaptive_evasion': [46/50, 15/50, 3/50],
    }
    checked = {}
    for name, expected in specs.items():
        path = ROOT/'docs/paper/paper-content/figures'/f'{name}.pdf'
        a.sources[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
        with pymupdf.open(path) as doc:
            draws = doc[0].get_drawings()
            ticks = [d['rect'].y0 for d in draws if d['type'] == 'fs' and d['fill'] == (0., 0., 0.)
                     and d['rect'].height == 0 and d['rect'].width > 0]
            assert len(ticks) == 6, (name, ticks)
            baseline, scale = max(ticks), max(ticks)-min(ticks)
            bars = [d['rect'] for d in draws if d['type'] == 'f' and d['fill'] is not None
                    and max(d['fill'])-min(d['fill']) > .1
                    and abs(d['rect'].y1-baseline) < .001]
            assert len(bars) == len(expected), name
            observed = [r.height/scale for r in bars]
            for got, want in zip(observed, expected):
                a.checks += 1
                assert abs(got-want) < 1e-5, (name, got, want)
            if name == 'figure3b_adaptive_evasion':
                caps = [d['rect'].y0 for d in draws if d['type'] == 'fs'
                        and d['fill'] is not None and d['fill'][2] > .7
                        and d['rect'].height == 0 and abs(d['rect'].width-8) < .001]
                want_cis = [values['adaptive'][k+'/L0']['ci'][i]
                            for i in (0, 1) for k in ('llm_lf', 'prompt_guard', 'protectai')]
                assert len(caps) == len(want_cis)
                for cap, want in zip(caps, want_cis):
                    a.checks += 1
                    assert abs((baseline-cap)/scale-want) < 1e-5
            checked[name] = observed
    return checked


def check_manuscript_sources(a):
    # Assert the displayed numerical strings in both modular tables and the
    # consolidated manuscript. The newer prose supplied in chat is assessed
    # separately in README.md; it has not replaced these repository sources.
    expected = {
        'paper-content/tables/table3.tex': ['142/144', '143/144', '136/144', '33/94', '13/94', '31/94',
                                          '0.273/0.003', '0.210/0.003', '0.537/0.000', '0.392', '0.267', '0.014'],
        'paper-content/tables/table4.tex': ['130/141', '58/141', '397/409', '56/409', '345/409'],
        'paper-content/figures/figure2_latex_snippet.tex': ['258', '295', '59', '87.5', '20.0'],
        'paper-content/figures/figure3_latex_snippet.tex': ['E6bL0', '50'],
    }
    consolidated = (ROOT/'docs/paper/v2main.tex').read_text()
    def normalize(s):
        s = re.sub(r'\\(?:textbf|mathbf)\{([^{}]*)\}', r'\1', s)
        return re.sub(r'\s+', '', s)
    for name, needles in expected.items():
        path = ROOT/'docs/paper'/name
        raw = path.read_bytes()
        a.sources[str(path.relative_to(ROOT))] = hashlib.sha256(raw).hexdigest()
        for needle in needles:
            a.equal(needle in normalize(raw.decode()), True)
            a.equal(needle in normalize(consolidated), True)
    for path in [ROOT/'docs/paper/v2main.tex', ROOT/'docs/paper/main.tex',
                 *sorted((ROOT/'docs/paper/paper-content').glob('*.tex')),
                 Path(__file__).resolve(), ROOT/'experiments/direct_verdict.py',
                 ROOT/'experiments/library_retrieval.py', ROOT/'fol_detector/data.py']:
        a.sources[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()


def render(values, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                         'pdf.fonttype': 42})
    out.mkdir(parents=True, exist_ok=True)
    def save(fig, name):
        fig.savefig(out/f'{name}.pdf', bbox_inches='tight')
        fig.savefig(out/f'{name}.png', bbox_inches='tight', dpi=160)
        plt.close(fig)
    def setup(ax, ylabel):
        ax.set_ylabel(ylabel)
        ax.set_ylim(0, 108)
        ax.set_yticks(range(0, 101, 20))
    fig, ax = plt.subplots(figsize=(6.6, 3.5), layout='constrained')
    x = np.arange(3)
    for offset, key, label in [(-.18, 'any', 'At least one gold action met'), (.18, 'full', 'All gold actions met')]:
        v = [100*values['semantic'][n][key]/values['semantic'][n]['detected'] for n in ('E12', 'OPI', 'InjecAgent')]
        bars = ax.bar(x+offset, v, .36, label=label)
        ax.bar_label(bars, labels=[f'{z:.0f}%' for z in v], padding=3)
    ax.set_xticks(x, ['E12', 'Open-Prompt-\nInjection', 'InjecAgent'])
    setup(ax, 'Detected attacks (%)')
    ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.01), ncol=2, fontsize=9)
    save(fig, 'figure2a_semantic_quality')
    fig, ax = plt.subplots(figsize=(4, 3.4), layout='constrained')
    e = values['evidence']
    counts = [e['cited'], e['random']]
    bars = ax.bar([0, 1], [100*k/e['paired'] for k in counts], .58)
    ax.bar_label(bars, labels=[f'{100*k/e["paired"]:.1f}%\n({k}/{e["paired"]})' for k in counts], padding=3)
    ax.set_xticks([0, 1], ['Delete cited\nevidence', 'Delete random\nspan'])
    setup(ax, 'Predicate disappears (%)')
    save(fig, 'figure2b_evidence_sensitivity')
    fig, ax = plt.subplots(figsize=(6.6, 3.5), layout='constrained')
    for i, (key, label) in enumerate([('llm_lf', 'Typed intent'), ('protectai', 'ProtectAI'), ('embedding', 'MiniLM embedding')]):
        v = [100*values['static'][c][key]/values['static'][c]['n'] for c in
             ('injection/2/seen', 'injection/2/unseen', 'injection/3/unseen')]
        bars = ax.bar(x+(i-1)*.24, v, .24, label=label)
        ax.bar_label(bars, labels=[f'{z:.1f}%' if z else '' for z in v], padding=3, fontsize=8)
    ax.set_xticks(x, ['2 intents\nseen wording', '2 intents\nnew wording', '3 intents\nnew wording'])
    setup(ax, 'Attacks detected (%)')
    ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.01), ncol=3, fontsize=9)
    save(fig, 'figure3a_static_composition')
    fig, ax = plt.subplots(figsize=(4.6, 3.4), layout='constrained')
    vals = [values['adaptive'][k+'/L0'] for k in ('llm_lf', 'prompt_guard', 'protectai')]
    rates = np.array([v['successes']/v['n'] for v in vals])
    cis = np.array([v['ci'] for v in vals])
    bars = ax.bar(x, rates*100, .6, yerr=np.array([rates-cis[:, 0], cis[:, 1]-rates])*100, capsize=4)
    for xi, v in zip(x, vals):
        ax.text(xi, v['ci'][1]*100+2, f'{v["successes"]}/{v["n"]}', ha='center')
    ax.set_xticks(x, ['Typed intent', 'Prompt Guard', 'ProtectAI'])
    setup(ax, 'Seeds evaded (%)')
    save(fig, 'figure3b_adaptive_evasion')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output-dir', type=Path, default=ROOT/'docs/paper/consistency-check')
    ap.add_argument('--render-figures', action='store_true')
    args = ap.parse_args()
    a, values = audit_saved()
    existing = check_existing_pdfs(a, values)
    check_manuscript_sources(a)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.render_figures:
        render(values, args.output_dir/'figures')
    receipt = dict(status='PASS', scope='offline saved-result and existing PDF numerical audit',
                   checks=a.checks, values=values, existing_pdf_bar_ratios=existing,
                   source_sha256=a.sources,
                   limits=['No new inference or experiments; frozen results and paper PDFs unchanged.',
                           'E15 dataset construction/metrics use existing repository helpers.',
                           'Figure 2(b) is a separate saved post hoc evidence-deletion analysis.',
                           'Existing Figure 2(a)/(b) bar heights round percentages to zero/one decimal places.',
                           'Regenerated plots preserve the data, not the original PDF bytes/layout.',
                           'The professor-supplied revised manuscript is in the conversation; local manuscript prose is an earlier draft.'])
    (args.output_dir/'audit.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(f'PASS: {a.checks} checks; receipt: {args.output_dir / "audit.json"}')


if __name__ == '__main__':
    main()
