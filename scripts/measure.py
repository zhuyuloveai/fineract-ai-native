"""Sample this instance, including PostgreSQL child processes. CPU = 100% per core."""
import os, re, sys, time, subprocess, statistics as stats, json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)
def job(n):
    out=subprocess.check_output(['launchctl','print','gui/'+str(os.getuid())+'/local.fineract.experience.'+n],text=True)
    return int(re.search(r'^\s*pid = (\d+)',out,re.M)[1])
ids={job(n):n for n in ['api','db','web']}
db=next(p for p,n in ids.items() if n=='db')
def sample():
    rss=dict.fromkeys(ids.values(),0)
    cpu={}
    for row in subprocess.check_output(['ps','-axo','pid=,ppid=,rss=,time='],text=True).splitlines():
        p,parent,rs,t=row.split()
        p=int(p)
        if p not in ids and int(parent)!=db: continue
        rss[ids.get(p,'db')]+=int(rs)/1024
        cpu[p]=sum(float(a)*(60**i) for i,a in enumerate(reversed(t.split(':'))))
    if not all(rss.values()): raise SystemExit('Some services stopped')
    return time.monotonic(),rss,cpu
def measure(seconds):
    start,initial,last=sample()
    t=start
    values=[]
    for _ in range(seconds):
        time.sleep(1)
        now,m,cpu=sample()
        pc=100*sum(v-last.get(k,0) for k,v in cpu.items())/(now-t)
        last,t=cpu,now
        values.append(dict(**m,total=sum(m.values()),cpu=pc))
    print('samples',len(values),'period_sec',round(t-start,1))
    for k in values[0]:
        items=[v[k] for v in values]
        print(k,'mean',round(stats.mean(items),2),'max',round(max(items),2))
    return values
if __name__=='__main__': measure(int(sys.argv[1]))
