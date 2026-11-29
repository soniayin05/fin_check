"""Offline secondary analysis of exported attempts; never rescores or calls models.

Prices checked 2026-11-28 at https://aistudio.google.com/docs/pricing.
Token fields: https://aistudio.google.com/api-reference/generate-content.
"""
import argparse
import json
from pathlib import Path
import random

PRICING = dict(model='gemini-3.5-flash-lite',service_tier='Standard',currency='USD',
               input_per_million=.30,cached_input_per_million=.03,output_per_million=2.50,
               checked_date='2026-11-28',source='https://aistudio.google.com/docs/pricing#gemini-3.5-flash-lite')


def text_cost(events):
    models=[e for e in events if e.get('kind')=='model']
    costs=[];missing=[]
    totals=dict(input_tokens=0,output_tokens=0,total_tokens=0,cached_tokens=0,thinking_tokens=0)
    for index,event in enumerate(models):
        reply=event.get('output') or {};usage=reply.get('usage') or {}
        if event.get('status')!='ok' or any(type(usage.get(k)) is not int or usage[k]<0 for k in ('promptTokenCount','candidatesTokenCount','totalTokenCount')):
            missing.append(index);continue
        prompt,candidate,total=(usage[k] for k in ('promptTokenCount','candidatesTokenCount','totalTokenCount'))
        cached=usage.get('cachedContentTokenCount',0);thinking=usage.get('thoughtsTokenCount',0);tool_prompt=usage.get('toolUsePromptTokenCount',0)
        if any(type(v) is not int or v<0 for v in (cached,thinking,tool_prompt)) or cached>prompt or prompt+candidate+thinking+tool_prompt!=total or reply.get('retries',0) or usage.get('serviceTier','standard') not in ('standard','unspecified'):
            missing.append(index);continue
        costs.append(((prompt-cached+tool_prompt)*.30+cached*.03+(candidate+thinking)*2.50)/1e6)
        totals['input_tokens']+=prompt+tool_prompt;totals['output_tokens']+=candidate+thinking
        totals['total_tokens']+=total;totals['cached_tokens']+=cached;totals['thinking_tokens']+=thinking
    return dict(**totals,model_calls=len(models),estimated_text_cost_usd=sum(costs) if models and not missing else None,
                known_successful_call_subtotal_usd=sum(costs),unavailable_model_events=missing)


def analyze(folder):
    artifacts=[json.loads(p.read_text()) for p in sorted(Path(folder).glob('run-*.json'))]
    if not artifacts:raise ValueError('Supply an export-eval directory with run-*.json')
    per_run=[]
    for artifact in artifacts:
        row=artifact['attempt'];events=artifact['events']
        result=dict(case_id=row['case_id'],system=row['system'],repeat=row['repeat'],**text_cost(events))
        faults=[(i,e) for i,e in enumerate(events) if e.get('kind')=='fault' and e.get('injected')]
        if faults:
            i,fault=faults[0]
            result['tool_available_after_fault']=any(e.get('kind')=='tool' and e.get('scope')=='evidence' and e.get('name')==fault.get('name') and e.get('status')=='ok' for e in events[i+1:])
            result['task_passed_after_fault']=row['score']['passed']
        per_run.append(result)
    summary={}
    for system in sorted({r['system'] for r in per_run}):
        primary=[r for r in per_run if r['system']==system and r['repeat']==0]
        values=[r['estimated_text_cost_usd'] for r in primary]
        summary[system]=dict(primary_tasks=len(primary),estimated_primary_text_cost_usd=sum(values) if all(v is not None for v in values) else None,
                             mean_estimated_text_cost_usd=sum(values)/len(primary) if primary and all(v is not None for v in values) else None,
                             unavailable_tasks=sum(v is None for v in values))
    rows={(a['attempt']['case_id'],a['attempt']['system']):a['attempt'] for a in artifacts if a['attempt']['repeat']==0}
    ids=sorted({case for case,system in rows if (case,'multi') in rows and (case,'multi_serial') in rows})
    latency=None
    if ids:
        differences=[rows[c,'multi']['latency_seconds']-rows[c,'multi_serial']['latency_seconds'] for c in ids]
        rng=random.Random(0)
        samples=sorted(sum(differences[rng.randrange(len(ids))] for _ in ids)/len(ids) for _ in range(1000))
        latency=dict(pair='multi minus multi_serial',cases=len(ids),mean_difference_seconds=sum(differences)/len(ids),ci95=[samples[25],samples[975]],resamples=1000,seed=0)
    return dict(pricing=PRICING,primary_cost_summary=summary,per_run=per_run,latency_contrast=latency,
                actual_billing='Not measured here; retain the separately attributed user billing snapshot.',
                limitations=['Secondary analysis of saved outcomes; original scores remain unchanged.',
                             'Text estimates exclude embedding and explicit cache-storage costs.',
                             'Retry charges, missing usage, unmatched token totals and nonstandard tiers remain unavailable.',
                             'Mean-latency bootstrap is supplementary and is not a production SLA.'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    output=args.output or args.directory/'recomputed-analysis.json'
    output.write_text(json.dumps(analyze(args.directory),indent=2)+'\n')
    print(output)
