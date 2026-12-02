import gc,os,json,urllib.request as U
gc.disable()
from functools import lru_cache
C=lru_cache(32768)
B=int.bit_count
D={(i%4*2+i//4%2,i//4):1<<i for i in range(32)}
N={b:chr(97+x)+str(y+1) for (x,y),b in D.items()}
Q,J,V={},{},{};F=(15<<28,15)
for (x,y),b in D.items():
 for s in range(3):
  q=[];j=[]
  for f in (-1,1):
   for r in ((1,),(-1,),(-1,1))[s]:
    a=D.get((x+f,y+r));z=D.get((x+2*f,y+2*r))
    if a:q.append(a)
    if z:j.append((a,z))
  Q[s,b]=[(z,N[b]+N[z]) for z in q];J[s,b]=j
  t=7-y if s else y;c=7-abs(7-2*x)
  V[s,b]=165+2*(c+7-abs(7-2*y)) if s==2 else 100+(0,1,2,5,10,18,34,0)[t]+c+16*(t==0)
E=0x0f0f0f0f;O=E<<4
L=0xeeeeeeee;R=0x77777777
@C
def value(p,t):
 v=0
 while p:
  b=p&-p;p-=b;v+=V[t,b]
 return v
def jumps(p,e,z):
 x=p&z<<1&L&((e<<1&E)|(e&O))
 y=p&z>>1&R&((e>>1&O)|(e&E))
 return x|y,(x&E)>>1|(x&O)|(y&O)<<1|(y&E)
@C
def caps(m,k,e,h,s):
 e|=h;p=m|k;a=~(p|e)
 j,u=jumps(p if not s else k,e>>4,a>>8) if not s or k else (0,0)
 i,w=jumps(p if s else k,e<<4,a<<8) if s or k else (0,0)
 return j|i,u<<4|w>>4
def mobility(m,k,a):
 l=a<<1&E&L|a&O;r=a>>1&O&R|a&E
 p=m|k
 return B(p&l)+B(p&r),m&~(l|r)
def scan(m,k,e,h,s):
 a=~(m|k|e|h)
 n,t=mobility(m,k,a<<4 if s else a>>4)
 if k:n+=mobility(0,k,a>>4 if s else a<<4)[0]
 j,u=caps(m,k,e,h,s)
 return value(m,s)+value(k,2)-40*B(t&~j),n,j,u
def walk(R,m,k,e,h,s,b,t,path,c):
 o=m|k|e|h|b
 end=True
 if t==2 or not b&F[s]:
  for a,z in J[t,b]:
   if a&(e|h) and not o&z:
    end=False;walk(R,m,k,e&~a,h&~a,s,z,t,path+N[z],c+1)
 if end:
  if t==2 or b&F[s]:k|=b
  else:m|=b
  R.append((c,path,(e,h,m,k,1-s)))
@C
def moves(P):
 m,k,e,h,s=P;j=caps(*P)[0];R=[];o=m|k|e|h
 for p,t in ((m,s),(k,2)):
  if j:p&=j
  while p:
   b=p&-p;p-=b;i=m&~b;l=k&~b
   if j:walk(R,i,l,e,h,s,b,t,N[b],0)
   else:
    for z,path in Q[t,b]:
     if z&o:continue
     K=t==2 or z&F[s]
     R.append((0,path,(e,h,i if K else i|z,l|z if K else l,1-s)))
 return R
@C
def val(P):
 m,k,e,h,s=P;a,n,j,u=scan(*P);b,l,g,w=scan(e,h,m,k,1-s)
 T=B(m|k|e|h);d=100*(B(m)-B(e))+165*(B(k)-B(h))
 return a-b+4*d//(3+T)+(6 if T<=8 else 2)*(n-l)+30*(B(m&(15<<(4 if s else 24))&~w)-B(e&(15<<(24 if s else 4))&~u)) if n or j else -20000
A={};H={};K={};gid=None
class Stop(Exception):pass
def search(P,d,a,b,q,i,get=A.get,hist=H.get):
 global left
 left-=1
 if left<0:raise Stop
 p=start+i
 if q>=40 or p>=400:return -10
 if d<=0:
  if not caps(*P)[0]:
   v=val(P);return v+i if v==-20000 else v
  d=0
 key=P,q,p if p>320 else 0
 hit=get(key);best=None
 if hit:
  D,v,f,best=hit
  v-=i*((v>19000)-(v< -19000))
  if D>=d and (not f or f==1 and v>=b or f==-1 and v<=a):return v
 R=moves(P)
 if not R:return i-20000
 if len(R)==1:
  c,h,S=R[0]
  v=-search(S,d-1+(S[1]!=P[3]),-b,-a,0 if c else q+1,i+1)
  return v
 L=[];killer=K.get(i)
 for c,h,S in R:
  x=B(P[3])-B(S[1]) if c else 0
  L.append((h==best,c+2*x,h==killer,hist(h,0),h,S,c,x))
 L.sort(reverse=True)
 orig=a;v=-30000
 for idx,(_,__,___,____,h,S,c,x) in enumerate(L):
  t=d-1+bool(x);z=0 if c else q+1
  if idx:
   w=-search(S,t-(idx>=3 and not c and d>2),-a-1,-a,z,i+1)
  if not idx or w>a:w=-search(S,t,-b,-a,z,i+1)
  if w>v:v=w;best=h
  if w>a:a=w
  if a>=b:
   if not c:K[i]=h;H[h]=hist(h,0)+d*d
   break
 A[key]=d,v+i*((v>19000)-(v< -19000)),1 if v>=b else -1 if v<=orig else 0,best
 return v
def pick(g):
 global gid,left,start
 if gid!=g['game']:
  gid=g['game'];A.clear();K.clear();H.clear()
 if len(A)>75000:A.clear()
 board,s,q=g['position'].split();q=int(q);s=int(s=='w')
 P=tuple(sum(1<<i for i,x in enumerate(board) if x==c) for c in ('bBwW','wWbB')[s])+(s,)
 R=moves(P);h=R[0][1];start=g['plies']
 if len(R)>1:
  left=24000+12000*(32-board.count('.')<10)
  try:
   for d in range(1,64):
    v=search(P,d,-30000,30000,q,0);h=A[P,q,start if start>320 else 0][3]
    if abs(v)>19000:break
  except Stop:pass
 return h
def post(p,x):
 return json.load(U.urlopen(os.environ['MAKEFUN_ENV_URL']+p,json.dumps(x).encode()))
if __name__=='__main__':
 while (g:=post('/game',{}))['status']!='done':
  while g['status']=='your_move':g=post('/move',dict(game=g['game'],move=pick(g)))
