from analysis import *
from experiment import make,records
for v in range(3):
 A=[x for x in data if x['v']==v]
 for m in ['summary','resolved','unresolved']:
  a=group(m,256,[v])
  print(m,v, 'hits,read,rule',sum(all(r['hits']) for r in a),sum(r['state_ok'] for r in a),sum(r['replay'] for r in a))
 for x in A:
  ts,o,cat,gold=make(x['i'],v)
  assert o==x['oracle'] and gold==x['gold'] and all(list(z)==x['catalog'][k] for k,z in cat.items())
  for r in x['results']:
   if r['method'] in ['resolved','unresolved']:
    assert r['memory']=='\n'.join(records(x['extracted'],r['method']=='resolved'))
 for x in A:
  if x['i']%8==0 and (v==0 or x['oracle']!=x['extracted']):
   print(x['i'],v,[ts for j,ts in enumerate(make(x['i'],v)[0]) if '$' in ts],x['catalog'],x['gold'],x['results'][1]['state'],x['results'][1]['answer']);break
print('reversals',sum(x['v']==2 and x['extracted'][-1][-1] and x['extracted'][-2][-1] for x in data))
print('same inputs different answers',sum(x['results'][1]['answer']!=x['results'][-4]['answer'] for x in data))
print('mean n',mean(x['n'] for x in data))

