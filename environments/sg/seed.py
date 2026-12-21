"""Initialize empty loopback-only SIT and UAT databases with synthetic samples."""
import sys,time,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'scripts'))
import demo
for port in [18081,18082]:
 demo.server=f'http://127.0.0.1:{port}/api/v1'
 print('Testing',port,flush=True)
 for attempt in range(60):
  try:
   count=demo.request('/clients?limit=1')['totalFilteredRecords']
   break
  except RuntimeError as e:
   if attempt==59 or ('502' not in str(e) and '503' not in str(e)): raise
   time.sleep(3)
 if count==0: demo.seed()
 else: print('Existing records; skipped seeding')
 print(demo.request('/loans?limit=10')['totalFilteredRecords'],'loans',flush=True)
