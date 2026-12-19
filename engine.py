import subprocess as sp,os,time,http.client,json
e=os.environ.get('ENGINE','.')
def start():
 global srv
 srv=sp.Popen([e+'/bin/llama-server.exe','-m',os.environ['MODEL'],'-ngl','99','-c','32768','-np','8','--port','18249'],stderr=open('newserver.txt','w'))
 time.sleep(7)
def call(url,**kw):
 c=http.client.HTTPConnection('127.0.0.1',18249,timeout=60)
 c.request('POST','/'+url,json.dumps(kw),{'Content-Type':'application/json'})
 return json.loads(c.getresponse().read())
if __name__=='__main__':
 start()
 try: print(call('tokenize',content='hello'))
 finally: srv.terminate()




