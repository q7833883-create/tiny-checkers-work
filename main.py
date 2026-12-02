import os,json,urllib.request as http
from functools import lru_cache
cache=lru_cache(24000)
B={};N={};D={};V={};S=[{},{}]
for i in range(32):
 r=i//4;f=i%4*2+r%2;b=1<<i
 B[f,r]=b;N[b]=chr(97+f)+str(1+r)
 c=7-abs(7-2*f)
 for s,p in enumerate((r,7-r)):
  V[s,b]=100+(0,1,2,5,10,18,34,0)[p]+c+16*(p==0)
 V[2,b]=165+2*c+2*(7-abs(7-2*r))
for (f,r),b in B.items():
 for s,y in enumerate((1,-1)):
  ds=[]
  for x in (-1,1):
   a=B.get((f+x,r+y),0)
   if a:
    ds.append((a,B.get((f+2*x,r+2*y),0)))
    h=a.bit_length()-b.bit_length();S[s][h]=S[s].get(h,0)|b
  D[s,b]=ds
 D[2,b]=D[0,b]+D[1,b]
def bits(n):
 while n:
  b=n&-n;yield b;n-=b
@cache
def moves(P):
 m,k,e,v,s=P
 occ=m|k|e|v;hits=[];steps=[]
 def walk(b,t,m,k,e,v,path,n):
  used=m|k|e|v;more=False
  for a,z in D[t,b]:
   if a&(e|v) and z and not z&used:
    more=True;put(b,z,t,m,k,e&~a,v&~a,path,n+1)
  if n and not more:hits.append((n,path,(e,v,m,k,1-s)))
 def put(b,z,t,m,k,e,v,path,n):
  path+=N[z];m&=~b;k&=~b
  crown=t!=2 and z&(15 if s else 15<<28)
  if t==2 or crown:k|=z
  else:m|=z
  if n and not crown:walk(z,t,m,k,e,v,path,n)
  else:(hits if n else steps).append((n,path,(e,v,m,k,1-s)))
 for t,mask in ((s,m),(2,k)):
  for b in bits(mask):
   walk(b,t,m,k,e,v,N[b],0)
   if not hits:
    for a,z in D[t,b]:
     if not a&occ:put(b,a,t,m,k,e,v,N[b],0)
 return hits or steps
@cache
def val(t,n):return sum(V[t,b] for b in bits(n))
C=int.bit_count
@cache
def leaf(P):
 m,k,e,v,s=P;free=~(m|k|e|v)
 def mob(m,k,s):
  return sum(C(mask&(k|(m if d==s else 0))&(free>>h if h>0 else free<<-h)) for d in (0,1) for h,mask in S[d].items())
 mat=100*(C(m)-C(e))+165*(C(k)-C(v))
 return val(s,m)+val(2,k)-val(1-s,e)-val(2,v)+4*mat//(3+C(~free))+2*(mob(m,k,s)-mob(e,v,1-s))
T={};gid=None
def pick(g):
 global gid
 board,side,q=g['position'].split();s=int(side=='w')
 P=tuple(sum(1<<i for i,x in enumerate(board) if x==c) for c in ('wWbB' if s else 'bBwW'))+(s,)
 if gid!=g['game']:T.clear();gid=g['game']
 M=moves(P);best=M[0][1]
 if len(M)==1:return best
 left=11000+4000*(C(P[0]|P[1]|P[2]|P[3])<10);K={};H={}
 def search(P,q,p,d,a,b):
  nonlocal left
  left-=1
  if left<0:raise TimeoutError
  j=g['plies']+p
  if q>=40 or j>=400:return 0
  M=moves(P)
  if not M:return p-20000
  if d<=0 and not M[0][0]:return leaf(P)
  key=P,q,j if j>320 else 0
  dep,w,f,pv=T.get(key,(-100,0,0,''))
  w-=p*((w>19000)-(w< -19000))
  if dep>=d and (not f or f==1 and w>=b or f==-1 and w<=a):return w
  old=a;top=-30000
  for i,(n,x,R) in enumerate(sorted(M,key=lambda u:(u[1]==pv,u[0]+2*C(P[3]^u[2][1]),u[1]==K.get(p),H.get(u[1],0)),reverse=True)):
   args=R,0 if n else q+1,p+1
   if i>=3 and d>2 and not n and -search(*args,d-2,-a-1,-a)<=a:continue
   w=-search(*args,d-1,-b,-a)
   if w>top:top=w;move=x
   a=max(a,w)
   if a>=b:
    if not n:K[p]=x;H[x]=H.get(x,0)+d*d
    break
  if len(T)>75000:T.clear()
  T[key]=d,top+p*((top>19000)-(top< -19000)),(top>=b)-(top<=old),move
  return top
 j=g['plies'];q=int(q)
 for d in range(1,64):
  try:search(P,q,0,d,-30000,30000)
  except TimeoutError:break
  best=T[P,q,j if j>320 else 0][3]
 return best
def post(route,data):
 return json.load(http.urlopen(http.Request(os.environ['MAKEFUN_ENV_URL']+route,json.dumps(data).encode(),{'Content-Type':'application/json'})))
if __name__=='__main__':
 while (g:=post('/game',{}))['status']!='done':
  while g['status']=='your_move':g=post('/move',dict(game=g['game'],move=pick(g)))
