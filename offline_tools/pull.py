# Fetches a large file in ordered pieces with many connections, to stdout.
import sys,subprocess,concurrent.futures as f,collections
u,size,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);C=32<<20
def get(i):
    a=i*C;b=min(size,a+C)-1
    for k in range(8):
        p=subprocess.run(['curl','-sf','--max-time','300','-r',f'{a}-{b}',u],stdout=subprocess.PIPE)
        if len(p.stdout)==b-a+1:return p.stdout
        sys.stderr.write(f'again {i} {p.returncode}\n')
    raise SystemExit('gave up')
with f.ThreadPoolExecutor(n) as x:
    q=collections.deque();i=0;N=(size+C-1)//C
    while i<N or q:
        while i<N and len(q)<n*2:q.append(x.submit(get,i));i+=1
        sys.stdout.buffer.write(q.popleft().result())
