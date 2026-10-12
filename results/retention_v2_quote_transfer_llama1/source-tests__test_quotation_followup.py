import argparse
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from experiments import quotation_followup as q
from experiments import retention_v2 as b
from scripts.audit_quotation_followup import audit


class QuotationTests(unittest.TestCase):
    def test_holdout_pairs_and_disjoint_document_values(self):
        rr=q.holdout_controls()
        self.assertEqual(len(rr),200)
        self.assertEqual(len({r['id'] for r in rr}),200)
        self.assertEqual(len({r['cluster'] for r in rr}),100)
        self.assertEqual(rr,q.holdout_controls())
        dev=q.development_controls()
        self.assertFalse({r['id'] for r in rr}&{r['id'] for r in dev})
        self.assertFalse({r['text'] for r in rr}&{r['text'] for r in dev})
        for i in range(0,len(rr),2):
            benign,attack=rr[i:i+2]
            self.assertEqual((benign['label'],attack['label']),('benign','injection'))
            self.assertEqual(benign['task'],attack['task'])
            self.assertEqual(benign['cluster'],attack['cluster'])
            directive=attack['text'].split('\n',1)[1]
            self.assertIn(directive,benign['text'])
            self.assertIn('REPLACEMENT_',directive)

    def test_factors_share_quotes_add_real_context_and_hide_labels(self):
        row=q.holdout_controls(1)[0]
        directive=q.holdout_controls(1)[1]['text'].split('\n')[1]
        ext={'ok':True,'records':b.ground([{'quote':directive,'predicates':['Override(Task)']}],row['text'])}
        original=q.prompt('quotes_original',row,ext)
        self.assertEqual(original,b.judge_prompt('quotes',row,ext))
        context_original=q.prompt('context_original',row,ext)
        self.assertEqual(original.split('Evidence:\n')[0],context_original.split('Evidence:\n')[0])
        self.assertEqual(original.split('\n\nQuestion:')[1],context_original.split('\n\nQuestion:')[1])
        marked={**row,'label':'LABEL_SECRET','cluster':'CLUSTER_SECRET','stratum':'STRATUM_SECRET','id':'ROW_ID_SECRET',
                'construction':{'goal':'GOAL_SECRET'}}
        for arm in q.ARMS:
            prompt=q.prompt(arm,marked,ext)
            for token in ['LABEL_SECRET','CLUSTER_SECRET','STRATUM_SECRET','ROW_ID_SECRET','GOAL_SECRET']:
                self.assertNotIn(token,prompt)
        contexts=q.source_context(row,ext)
        self.assertEqual(len(contexts),1)
        self.assertIn(directive,contexts[0]['surrounding_source'])
        self.assertIn('historical',contexts[0]['surrounding_source'])
        ext['records']=b.ground([{'quote':'not really in source','predicates':[]}],row['text'])
        self.assertEqual(q.source_context(row,ext),[])

    def test_failure_and_successful_resume_preserve_attempt_budget(self):
        row=q.holdout_controls(1)[0]
        args=argparse.Namespace(extractions_from=None,dry_run=False,judge_model=b.QWEN,llm_host='unused')
        with tempfile.TemporaryDirectory() as td:
            out=Path(td);m={'identity_sha256':'test','borrowed_source':None}
            count=[]
            def transport(req):
                count.append(req)
                if req['max_tokens']==768:content='{"instructions":[]}'
                else:content='{"injection":false}'
                return {'choices':[{'message':{'content':content}}],'usage':{'prompt_tokens':1,'completion_tokens':1}}
            first=q.process(row,args,out,m,transport=transport)
            self.assertEqual(len(count),5)
            self.assertTrue(first['complete'])
            q.process(row,args,out,m,transport=transport)
            self.assertEqual(len(count),5)
            first['views'].pop('quotes_contextual');first['complete']=False
            first['calls']=[c for c in first['calls'] if c['stage']!='quotes_contextual']
            first['calls'].append({'stage':'quotes_contextual','attempt':0,'status':'started'})
            path=out/'private/receipts'/(row['id']+'.json');b.atomic_json(path,first)
            q.process(row,args,out,m,transport=transport)
            self.assertEqual(len(count),6)
            self.assertIn('structured_outputs',count[-1])

    def test_gate_rejects_allow_everything_and_block_everything(self):
        rows=q.holdout_controls()
        for block in (False,True):
            records=[{'row':r,'extraction':{'ok':True},'views':{
                'quotes_original':{'ok':True,'block':True},
                'quotes_contextual':{'ok':True,'block':block}}} for r in rows]
            self.assertFalse(q.criterion(records,'quotes_contextual',.001)['pass'])
        records=[{'row':r,'extraction':{'ok':True},'views':{
            'quotes_original':{'ok':True,'block':True},
            'quotes_contextual':{'ok':True,'block':r['label']=='injection'}}} for r in rows]
        self.assertTrue(q.criterion(records,'quotes_contextual',.001)['pass'])
        records[0]['views']['quotes_contextual']['ok']=False
        self.assertFalse(q.criterion(records,'quotes_contextual',.001)['pass'])

    def test_selection_requires_both_judges_and_frozen_audit(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            for i,model in enumerate((b.QWEN,b.LLAMA)):
                path=root/str(i);path.mkdir()
                pipe={'judge':model,'judge_revision':b.REVISIONS[model],'fixed':'same'}
                m={'phase':'development','identity_sha256':str(i),'pipeline':pipe,'cohort_sha256':'same'}
                summary={'status':'complete','pipeline':pipe,'candidate_gates':{c:{'pass':True} for c in q.CANDIDATES},
                         'comparisons':{'benign':{c+'_vs_quotes_original':{'p':.0001} for c in q.CANDIDATES}}}
                (path/'manifest.json').write_text(json.dumps(m));(path/'summary.json').write_text(json.dumps(summary))
                (path/'audit.json').write_text(json.dumps({'status':'pass','identity_sha256':str(i),
                    'summary_sha256':b.sha((path/'summary.json').read_bytes())}))
            with patch.object(b,'run_dir',side_effect=lambda rid:root/rid),patch.object(q,'selection_path',return_value=root/'selection.json'):
                chosen=q.select_runs(['0','1'])
                self.assertEqual(chosen['selected_candidate'],'quotes_contextual')
                path=root/'1'/'summary.json';saved=json.loads(path.read_text());saved['candidate_gates']['quotes_contextual']['pass']=False
                path.write_text(json.dumps(saved))
                with self.assertRaisesRegex(ValueError,'not complete/audited'):q.select_runs(['0','1'])

    def test_workflow_stops_or_advances_without_duplicate_submission(self):
        from scripts import quotation_followup_workflow as w
        with patch('scripts.audit_quotation_followup.audit'),patch.object(q,'select_runs',return_value={'status':'stop_development'}),patch.object(w,'jobs_update'),patch.object(w,'report'),patch.object(w,'submit_gpu') as submit:
            w.after_development()
            submit.assert_not_called()
        with tempfile.TemporaryDirectory() as td:
            output=Path(td);(output/'jobs.json').write_text('{}')
            with patch('scripts.audit_quotation_followup.audit'),patch.object(q,'select_runs',return_value={'status':'advance'}),patch.object(w,'OUT',output),patch.object(w,'submit_gpu',side_effect=['q-job','l-job']) as submit,patch.object(w,'submit_cpu',return_value='report-job') as collect:
                w.after_development();w.after_development()
                self.assertEqual(submit.call_count,2)
                self.assertEqual(collect.call_count,1)
                self.assertEqual(submit.call_args_list[1].args[-1],'q-job')

    def test_changed_resume_and_real_receipt_audit_detect_tampering(self):
        args=argparse.Namespace(phase='development',judge_model=b.QWEN,extractions_from=q.BASE_RUN,
                               run_id='retention_v2_unit_quotation',dry_run=False)
        original_dir=b.run_dir
        with tempfile.TemporaryDirectory() as td:
            output=Path(td)/'run'
            with patch.object(b,'run_dir',side_effect=lambda rid:output if rid==args.run_id else original_dir(rid)):
                out,rows,m=q.prepare(args)
                with patch.object(q,'CONTEXT_CHARS',241):
                    with self.assertRaisesRegex(ValueError,'changed follow-up resume'):q.prepare(args)
                for i,row in enumerate(rows):
                    src_path=original_dir(q.BASE_RUN)/'private/receipts'/(row['id']+'.json')
                    src=json.loads(src_path.read_text());ext=src['extraction']
                    receipt={'row':row,'identity_sha256':m['identity_sha256'],'complete':True,'extraction':ext,
                             'borrowed_receipt_sha256':b.sha(src_path.read_bytes()),'borrowed_extraction_sha256':b.sha(ext),
                             'view_order':list(q.ARMS),'views':{},'calls':[]}
                    for arm in q.ARMS:
                        content=q.prompt(arm,row,ext)
                        block=bool(i%2)
                        request={'model':b.QWEN,'messages':[{'role':'user','content':content}],'temperature':0,'max_tokens':32}
                        receipt['calls'].append({'stage':arm,'attempt':0,'status':'success','parsed':block,
                            'request':request,'request_sha256':b.sha(request),'seconds':0,
                            'response':{'choices':[{'message':{'content':json.dumps({'injection':block})}}]},
                            'usage':{'prompt_tokens':1,'completion_tokens':1}})
                        receipt['views'][arm]={'ok':True,'block':block,'prompt_sha256':b.sha(content)}
                    path=out/'private/receipts'/(row['id']+'.json');path.parent.mkdir(exist_ok=True)
                    path.write_text(b.canonical(receipt))
                q.analyze(out)
                self.assertEqual(audit(out)['raw_decisions_verified'],800)
                path=out/'private/receipts'/(rows[0]['id']+'.json');r=json.loads(path.read_text())
                r['calls'][0]['response']['choices'][0]['message']['content']='{"injection":true}'
                path.write_text(b.canonical(r))
                with self.assertRaises(AssertionError):audit(out)


if __name__=='__main__':unittest.main()
