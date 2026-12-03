"""Independent recompute of Exp 03 follow-up numbers from raw preds (no import of analyze_followup)."""
import json, re, glob, random, math, sys
from math import comb
R=sys.argv[1] if len(sys.argv)>1 else 'results/followup'
def L(c,p,b):
    d={}
    for l in open(f'{R}/{c}/seed_42/{p}/preds_{b}.jsonl'):
        r=json.loads(l); assert r['id'] not in d; d[r['id']]=r
    return d
cells=['lean_2M','nl_2M','base']; ps=['eval_exp01_prompt','eval_boxed_instruction']; bs=['math500','gsm8k']
D={(c,p,b):L(c,p,b) for c in cells for p in ps for b in bs}
bad=0
for (c,p,b),d in D.items():
    n=len(d); k=sum(r['correct'] is True for r in d.values())
    bx=sum('\\boxed' in r['pred_raw'] for r in d.values())
    na=sum(r['pred_answer'].strip()=='' for r in d.values())
    s=json.load(open(f'{R}/eval_summaries_and_train_metrics.json'))[f'{c}/seed_42/{p}/eval_summary.json']['benchmarks']['MATH-500' if b=='math500' else 'GSM8K']
    ok=(s['n_correct']==k and s['n_total']==n)
    bad+=not ok
    print(f'{c:8}{p:24}{b:8} n={n} k={k} acc={k/n:.4f} boxed={bx/n:.4f} noans={na/n:.4f} summary_match={ok}')
def mc(a,b):
    n=a+b; 
    if n==0: return 1.0
    return min(1.0,2*sum(comb(n,i) for i in range(min(a,b)+1))/2**n)
def pair(x,y):
    ids=set(x)&set(y); a=sum(x[i]['correct'] and not y[i]['correct'] for i in ids); b=sum(y[i]['correct'] and not x[i]['correct'] for i in ids); return a,b,mc(a,b)
for b in bs:
  for p in ps: print(b,p,'lean-nl',pair(D['lean_2M',p,b],D['nl_2M',p,b]),'lean-base',pair(D['lean_2M',p,b],D['base',p,b]))
  for c in cells: print(b,c,'instr-vs-orig',pair(D[c,ps[1],b],D[c,ps[0],b]))
for b in bs:
    ids=sorted(D['lean_2M',ps[0],b]); 
    g=lambda p,S:sum(D['lean_2M',p,b][i]['correct']-D['nl_2M',p,b][i]['correct'] for i in S)
    g0,g1=g(ps[0],ids),g(ps[1],ids); print(b,'gaps',g0/len(ids),g1/len(ids),'recovery',1-g1/g0)
    rng=random.Random(7); bo=[]
    for _ in range(5000):
        S=[rng.choice(ids) for _ in ids]; a=g(ps[0],S)
        if a: bo.append(1-g(ps[1],S)/a)
    bo.sort(); print(' indep bootstrap CI',bo[int(.025*len(bo))],bo[int(.975*len(bo))])
# spot check grading: exact-string agreement of pred_answer vs gold among 'correct' flags
for b in bs:
    d=D['lean_2M',ps[1],b]; mism=[r for r in d.values() if r['correct'] and r['pred_answer'].strip()!=r['gold'].strip()]
    fn=[r for r in d.values() if not r['correct'] and r['pred_answer'].strip()==r['gold'].strip()]
    print(b,'correct-but-not-string-equal',len(mism),'string-equal-but-marked-wrong',len(fn))
    for r in mism[:4]: print('   gold',repr(r['gold']),'pred',repr(r['pred_answer']))
print('SUMMARY MISMATCHES',bad)
