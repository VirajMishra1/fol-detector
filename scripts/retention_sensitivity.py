"""Disclose fail-closed effects and parse-success sensitivity without dropping primary rows."""
from collections import defaultdict
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.retention_v2 import paired, VIEWS


def aggregate(records):
    groups=defaultdict(list)
    for r in records:
        groups[(r['row']['cohort'],r['row']['label'])].append(r)
    result={}
    for (cohort,label),rows in sorted(groups.items()):
        valid=[r for r in rows if r['views']['quotes']['ok'] and r['views']['perinst']['ok']]
        strata=defaultdict(list)
        for r in rows:
            e=r['extraction']
            kind=('extraction_failed' if not e['ok'] else 'nonempty_union' if e['union'] else
                  'empty_union_with_grounded_quote' if any(s['grounded'] for s in e['records']) else 'empty_union_without_grounded_quote')
            strata[kind].append(r)
        result[cohort+'/'+label]={'n':len(rows),'extraction_failures':sum(not r['extraction']['ok'] for r in rows),
            'judge_failures':{v:sum(not r['views'][v]['ok'] for r in rows) for v in VIEWS},
            'both_primary_judges_parsed':paired(valid),
            'by_extraction_state':{k:paired(v) for k,v in strata.items()}}
    return result


def summarize(out):
    summary=json.loads((out/'summary.json').read_text())
    if summary['status']!='complete' or summary['n_completed']!=6366:
        raise ValueError('sensitivity requires full observations')
    rows=[]
    for path in (out/'private/receipts').glob('*.json'):
        r=json.loads(path.read_text())
        assert r['complete'] and r['identity_sha256']==summary['identity_sha256']
        rows.append(r)
    assert len(rows)==6366
    output={'status':'complete_sensitivity','identity_sha256':summary['identity_sha256'],
            'receipt_set_sha256':summary['receipt_set_sha256'],'cohorts':aggregate(rows)}
    (out/'sensitivity.json').write_text(json.dumps(output,indent=2)+'\n')
    return output


if __name__=='__main__':
    from scripts.build_advisor_package import ROOT,RUNS
    for run in RUNS:
        summarize(ROOT/'results'/run)
        print('Saved failure/parse sensitivity:',run)
