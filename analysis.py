import json,glob,numpy as np,collections,os,csv
from pathlib import Path
from statistics import mean
data=[json.load(open(p)) for p in sorted(glob.glob('final/*.json')) if int(Path(p).stem.split('-')[0])>=40]
assert len(data)==240
R={}
for d in data:
 i,v=d['i'],d['v']
 for r in d['results']:
  m,c=r['method'],r['cap']
  assert m=='full' or r['tokens']<=c
  R[i,v,m,c]=r
def avg(x):return round(100*mean(x),2)
def group(m,c=256,V=(0,1,2)):
 return [r for (i,v,n,k),r in R.items() if n==m and k==c and v in V]
print('length range',min(x['n'] for x in data),max(x['n'] for x in data),'empty',sum(not x['gold'] for x in data),'n',len(R))
for m,c in dict.fromkeys((m,c) for i,v,m,c in R):
 a=group(m,c)
 print(m,c,*[sum(r['exact'] for r in group(m,c,[v])) for v in range(3)],*[sum(r[k] for r in a) for k in ['exact','valid','violation','state_ok','replay','cut']],sum(all(r['hits']) for r in a),round(mean(r['tokens'] for r in a),1),max(r['tokens'] for r in a),*[round(mean(r[k] for r in a)*1000,2) for k in ['build','answer_time']],np.mean([r['usage'] for r in a],axis=0).round(1))
idx=np.random.default_rng(4221).integers(0,80,(10000,80))
for m,k in [('summary','exact'),('unresolved','exact'),('summary','state_ok'),('unresolved','state_ok'),('summary','replay')]:
 for V in [[0],[1],[2],[1,2]]:
  a=np.array([[int(R[i,v,'resolved',256][k])-int(R[i,v,m,256][k]) for v in V] for i in range(40,120)])
  print(m,k,V,round(a.mean()*100,2),np.percentile(a[idx].mean(axis=(1,2))*100,[2.5,97.5]),(a>0).sum(),(a<0).sum())
for v in range(3):
 D=[x for x in data if x['v']==v]
 print(v,'extraction errors',sum(x['oracle']!=x['extracted'] for x in D),'wrong price',sum([a for a in x['oracle'] if a[1]=='price' and a[3]][-1][2]!=[a for a in x['extracted'] if a[1]=='price' and a[3]][-1][2] for x in D))
 print('right read wrong answer',sum(r['state_ok'] and not r['exact'] for r in group('resolved',256,[v])))
print('30-case audit')
with open('audit.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['family','variant','method','extraction_correct','memory','readback','answer','gold'])
 for d in data:
  if d['i']%8:continue
  for r in d['results'][:7]:w.writerow([d['i'],d['v'],r['method'],d['extracted']==d['oracle'],r['memory'],r['state'],r['answer'],d['gold']])

