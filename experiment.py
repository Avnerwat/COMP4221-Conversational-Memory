import engine as E, random,re,json,math,sys,time,functools,concurrent.futures as cf,os
from time import perf_counter as clock
@functools.lru_cache(50000)
def size(s):return len(E.call('tokenize',content=s)['tokens'])
def llm(s,n,letters=""):
 p='<|im_start|>user\n'+s+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
 options={}
 if letters=='state':options['grammar']='root ::= [0-9]+ "," ("red" | "blue" | "black" | "green" | "unknown") "," [0-9]+'
 elif letters:options['grammar']=f'root ::= "NONE" | [{letters}] ("," [{letters}])*'
 x=E.call('completion',**options,prompt=p,n_predict=n,temperature=0,seed=42,cache_prompt=False)
 return x['content'].strip(),size(p),x['tokens_predicted'],x.get('stop_type','')=='limit'
query='Which backpacks meet my price limit, required color and minimum capacity in liters?'
def make(i,v):
 r=random.Random(7300+i); split=min(i//20,2)
 old,new=r.sample(range(400,1100,100),2); color=r.choice(['red','blue','black','green']);lit=r.choice([15,20,25,30])
 turns=[]; oracle=[]
 def add(s,k='',a='',ok=True):
  if k:oracle.append([len(turns),k,str(a),ok])
  turns.append(s)
 add('User: I need a backpack. My price limit is $%d.'%old,'price',old)
 add('User: Required color is '+color+'.','color',color)
 add('User: Minimum capacity is %d liters.'%lit,'capacity',lit)
 pos=r.randrange(4,29); hyp=r.randrange(pos+1,36)
 for j in range(r.randrange(36,53)):
  item=r.choice('straps seams buckles pockets zippers logos handles linings'.split())
  feature=r.choice('cleaning replacement storage shipping repair inspection maintenance'.split())
  add(f'User: Can you explain how {feature} works for the {item}? I am curious about this detail, but it will not affect my choice.')
  add(f'Assistant: For {item}, check the guide for {feature} and ask the shop for details. Different brands may use different materials and offer different services.')
  if j==pos:
   t=r.choice([['Set my budget to $','My new limit is $'],['My ceiling is now $','Switch the cap to $'],['I can only spend $','Put me down for $','Make that $','I have settled on $','Would you set my actual limit to $']][split])
   if v:add('User: '+t+str(new)+('?' if t.startswith('Would') else '.'),'price',new)
   else:add('User: My original requirements still stand.')
  if j==hyp:
   t=r.choice([['What if I had $'],['Imagine I had $'],['Suppose I could pay $','My friend can spend $','Just exploring options at $','I once had a limit of $','Could I do better with $']][split])
   if v==2:add('User: '+t+str(old)+('?' if t.startswith('Could') else '.'),'price',old,False)
   else:add('User: Thanks for the explanation.')
 limit=new if v else old
 # Keep catalogue independent of variant
 z=random.Random(9400+i); other=next(c for c in ['blue','red'] if c!=color)
 rows=[[(old+new)//2,color,lit],[min(old,new),color,lit-5],[min(old,new),other,lit+5]]
 rows+=[[z.randrange(3,12)*100,z.choice([color,color,other]),lit+z.choice([-5,0,5])] for _ in range(z.randint(2,5))]
 z.shuffle(rows)
 cat={chr(65+k):a for k,a in enumerate(rows)}
 gold=[k for k,(p,c,l) in cat.items() if p<=limit and c==color and l>=lit]
 return turns,oracle,cat,gold
def extract(ts):
 out=[]
 for j,t in enumerate(ts):
  m=re.search(r'\$(\d+)|color is (\w+)|(\d+) liters',t)
  if m:out.append([j,['price','color','capacity'][m.lastindex-1],m[m.lastindex],not re.search(r'\?|suppose|imagine|friend|exploring|what if',t,re.I)])
 return out
def records(a,resolve):
 b=[x for x in a if x[-1]]
 if resolve:b=sorted({x[1]:x for x in b}.values())
 return [f'Turn {j+1} | {k} = {x}' for j,k,x,_ in b]
def bm(ts):
 words=lambda s:re.findall('[a-z]+',s.lower())
 ds=list(map(words,ts));n=len(ts);avg=sum(map(len,ds))/n
 def score(i):
  d=ds[i];s=.2*i/n
  for w in set(words(query)):
   f=d.count(w)
   if f:s+=math.log((n+1)/(sum(w in a for a in ds)+.5))*2.2*f/(f+1.2*(.25+.75*len(d)/avg))
  return s
 return sorted(range(n),key=score,reverse=True)
def pack(lines,order,cap):
 a=[]
 for j in order:
  b=sorted(a+[j]);s='\n'.join(lines[k] for k in b)
  if size(s)>cap:break
  a=b
 return '\n'.join(lines[k] for k in a)
def run(iv):
 i,v=iv;path=f'final/{i:03}-{v}.json'
 if os.path.exists(path):return
 ts,o,cat,gold=make(i,v);h='\n'.join(ts);n=size(h);assert 2000<=n<=3600,n
 res=[];a=extract(ts)
 for cap in [256,512]:
  for name in ['summary','resolved','unresolved','bm25','recent']+(['oracle','oracle_raw']+(['full'] if i%8==0 else []) if cap==256 else []):
   t=clock();ci=co=0;cut=False
   if name=='summary':
    mem,ci,co,cut=llm(h+'\nTask: '+query+f'\nWrite a short prose summary of only the current confirmed shopping constraints in at most {cap} tokens. Preserve exact numbers and color. Replace superseded values. Ignore hypothetical or third-party amounts. Do not answer the task.',cap)
    while size(mem)>cap:mem=mem[:-1]
   elif name=='full':mem=h
   elif name in ('recent','bm25'):mem=pack(ts,bm(ts) if name=='bm25' else reversed(range(len(ts))),cap)
   else:
    b=records(o if name.startswith('oracle') else extract(ts),name in ('oracle','resolved'))
    mem=pack(b,reversed(range(len(b))),cap)
   cost=clock()-t;length=size(mem);assert length<=cap or name=='full'
   prompt='Memory (later confirmed values override earlier ones):\n'+mem+'\n'+query+'\nID price color liters\n'+'\n'.join(k+' '+' '.join(map(str,x)) for k,x in cat.items())+'\nInclude every item with price <= limit, matching color AND liters >= minimum. Output only comma-separated IDs like A,C or NONE for an empty set.'
   t=clock();ans,ai,ao,tr=llm(prompt,32,''.join(cat));at=clock()-t
   pred=[] if ans=='NONE' else [x.strip() for x in ans.split(',')]
   valid=not tr and len(set(pred))==len(pred) and all(x in cat for x in pred)
   facts={k:x for _,k,x,y in o if y}
   hits=[bool(re.search(r'\b'+x+r'\b',mem,re.I)) for x in facts.values()]
   t=clock()
   state,si,so,st=llm("Read the shopping memory. Use the latest confirmed values. Ignore guesses, past limits, friends and what-if questions. Return price ceiling,color,minimum liters as CSV without units. Use 0 or unknown for missing fields.\\n"+mem+"\\nCurrent constraints:",24,'state')
   rt=clock()-t
   fields=state.split(',')
   recovered=[k for k,(p,c,l) in cat.items() if p<=int(fields[0]) and c==fields[1] and l>=int(fields[2])] if len(fields)==3 and not st and '0' not in fields and 'unknown' not in fields else None
   res.append(dict(state=state,state_ok=fields==list(facts.values()) and not st,filtered=recovered,replay=recovered==gold,read_time=rt,read_usage=[si,so],method=name,cap=cap,memory=mem,tokens=length,build=cost,answer_time=at,usage=[ci,co,ai,ao],cut=cut,answer=ans,valid=valid,exact=valid and sorted(pred)==gold,violation=any(x in cat and x not in gold for x in pred),hits=hits))
 with open(path+'.tmp','w') as f:json.dump(dict(i=i,v=v,n=n,oracle=o,extracted=a,catalog=cat,gold=gold,results=res),f)
 os.replace(path+'.tmp',path)
if __name__=='__main__':
 os.makedirs('final',exist_ok=True);E.start()
 try:
  with cf.ThreadPoolExecutor(6) as pool:
   for j,_ in enumerate(pool.map(run,[(i,v) for i in range(*map(int,sys.argv[1:])) for v in range(3)])):
    if j%12==0:print(j,flush=True)
 finally:E.srv.terminate()

