import time,subprocess as sp,sys,json,pathlib
start=time.time()
p=sp.Popen([sys.executable,'-u','experiment.py','40','120'])
with open('gpu.csv','w') as f:
 print('elapsed_s,device_MiB',file=f)
 while p.poll() is None:
  m=sp.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True).strip()
  print(round(time.time()-start,2),m,sep=',',file=f,flush=True)
  time.sleep(2)
assert p.returncode==0

