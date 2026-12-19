from analysis import *
import re
for m in ['resolved','unresolved','oracle','oracle_raw','summary','bm25','recent']:
 for v in range(3):
  stats=collections.Counter()
  for d in data:
   if d['v']!=v:continue
   r=R[d['i'],v,m,256]
   s=re.sub(r'turn [0-9]+ [|]','',r['memory'].lower())
   def value(q):
    a=set(re.findall(q,s))
    return a.pop() if len(a)==1 else None
   p=value(r'\b([4-9]00|1000)\b')
   c=value(r'\b(red|green|blue|black)\b')
   l=value(r'\b(15|20|25|30)\b')
   if p and c and l:
    stats['covered']+=1
    a=[k for k,(x,y,z) in d['catalog'].items() if x<=int(p) and y==c and z>=int(l)]
    stats['exact']+=a==d['gold']
    stats['state']+=[p,c,l]==list({k:x for _,k,x,y in d['oracle'] if y}.values())
   stats['direct_empty']+=r['answer']=='NONE'
  print(m,v,dict(stats))


