import gc,os,json,urllib.request as U
from functools import lru_cache
gc.disable()
C=lru_cache(32768)
bc=int.bit_count
D=(4,5),(-4,-5)
S={};V={};J={};P=[0,0];R=[0,0]
for i in range(32):
 y,x=divmod(i,4);x=2*x+y%2
 b=1<<(i+(y+1)//2);S[b]=chr(97+x)+str(y+1)
 c=7-abs(7-2*x)
 for s in (0,1):
  r=7-y if s else y
  V[b,s]=c+(16,1,2,5,10,18,34,0)[r]
  if r==7:P[s]|=b
  if r==6:R[s]|=b
 V[b,2]=2*(c+7-abs(7-2*y))
A=sum(S)
def sh(b,d):return b<<d if d>0 else b>>-d
for b in S:
 for s,ds in enumerate((*D,D[0]+D[1])):
  J[b,s]=[(v,sh(v,d)&A) for d in ds if (v:=sh(b,d)) in S]
def bits(b):
 while b:
  x=b&-b;yield x;b-=x
def walk(out,b,k,m,h,e,t,s,path,n):
 free=A&~(m|h|e|t|b);more=False
 if k or not b&P[s]:
  for v,w in J[b,2 if k else s]:
   if v&(e|t) and w&free:
    more=True;walk(out,w,k,m,h,e&~v,t&~v,s,path+S[w],n+1+2*bool(t&v))
 if n and not more:
  king=k or b&P[s];out.append((n,path,(e,t,m|(0 if king else b),h|(b if king else 0),1-s)))
def masks(g):
 m,h,e,t,s=g;F=A^(m|h|e|t);E=e|t
 j=((F>>8&E>>4)|(F>>10&E>>5))&(h if s else m|h)
 j|=((F<<8&E<<4)|(F<<10&E<<5))&(m|h if s else h)
 return F,j
@C
def moves(g):
 m,h,e,t,s=g;o=[];F,j=masks(g)
 if j:
  for b in bits(j):walk(o,b,b&h,m&~b,h&~b,e,t,s,S[b],0)
 else:
  for b in bits(m|h):
   for v,_ in J[b,2 if b&h else s]:
    if v&F:
     k=b&h or v&P[s];o.append((0,S[b]+S[v],(e,t,(m&~b)|(0 if k else v),(h&~b)|(v if k else 0),1-s)))
 return o
@C
def val(m,s):return sum(V[b,s] for b in bits(m))
def side(m,h,e,t,s,f,F):
 v=val(m,s)+val(h,2);E=e|t
 a,b,c,d=F>>4,F>>5,F<<4,F<<5
 if s:a,b,c,d=c,d,a,b
 mob=bc(a&(m|h))+bc(b&(m|h))+bc(c&h)+bc(d&h)
 if s:ok=a|b|(a&E)<<4|(b&E)<<5;th=a&(t>>4)|b&(t>>5)|c&(E<<4)|d&(E<<5)
 else:ok=a|b|(a&E)>>4|(b&E)>>5;th=a&(t<<4)|b&(t<<5)|c&(E>>4)|d&(E>>5)
 return v+mob*(2+f//2)-40*bc(m&~ok)+(30+2*f)*bc(m&R[s]&~th)
@C
def ev(g):
 m,h,e,t,s=g;F=A^(m|h|e|t);T=bc(A^F);f=min(8,max(0,16-T));v=100*(bc(m)-bc(e))+165*(bc(h)-bc(t))
 return v+4*v//(3+T)+side(*g,f,F)-side(e,t,m,h,1-s,f,F)
T={};H={};K={};gid=None
bad=fb=N=0
def search(g,q,p,d,a,b,i):
 global N
 N-=1
 if N<0:raise TimeoutError
 if q==40:return -10
 if d<1 and p<400:
  m,h,e,t,s=g;F=A^(m|h|e|t)
  if (F>>4|F>>5)&(h if s else m|h) or (F<<4|F<<5)&(m|h if s else h) or masks(g)[1]:return ev(g)
  return i-20000
 L=moves(g)
 if not L:return i-20000
 if p==400:return -10
 key=g,q,max(320,p);j,v,u,h=T.get(key,(0,0,0,''))
 v-=i*((v>19000)-(v< -19000))
 if j>=d and (not u or u==1 and v>=b or u==-1 and v<=a):return v
 orig=a;best=-30000
 order=[(x==h,n,x==K.get(i),H.get(x,0),x,G) for n,x,G in L];order.sort(reverse=True)
 for z,(_,n,_,_,h,G) in enumerate(order):
  k=d-1+(G[1]!=g[3]);Q=0 if n else q+1
  if z:v=-search(G,Q,p+1,k-(z>=3 and not n and d>2),-a-1,-a,i+1)
  if not z or v>a:v=-search(G,Q,p+1,k,-b,-a,i+1)
  if v>best:best,m=v,h
  a=max(a,v)
  if a>=b:
   if not n:K[i]=h;H[h]=H.get(h,0)+d*d
   break
 if len(T)>=75000:T.clear()
 T[key]=d,best+i*((best>19000)-(best< -19000)),(best>=b)-(best<=orig),m
 return best
def pick(o):
 global gid,N,bad,fb
 l,s,q=o['position'].split();s=int(s=='w');q=o['no_capture_plies'];p=o['plies']
 g=tuple(sum(b for b,x in zip(S,l) if x==c) for c in ('wWbB' if s else 'bBwW'))+(s,)
 M=[h for _,h,_ in moves(g)];L=o.get('legal_moves',M);bad+=set(M)!=set(L)
 if gid!=o['game'] or len(T)>75000:T.clear();gid=o['game']
 if not L or q>=40 or p>=400:return
 m=L[0];key=g,q,max(320,p)
 if len(L)>1:
  N=24000+12000*(l.count('.')>22)
  try:
   for d in range(1,64):
    search(g,q,p,d,-30000,30000,0);h=T[key][3]
    if h not in L:bad+=1;fb+=1;del T[key];break
    m=h
  except TimeoutError:fb+=1
 return m
def post(r,o):return json.load(U.urlopen(os.environ['MAKEFUN_ENV_URL']+r,json.dumps(o).encode()))
if __name__=='__main__':
 while (o:=post('/game',{}))['status']!='done':
  while o['status']=='your_move' and (m:=pick(o)):o=post('/move',dict(game=o['game'],move=m))
 print(bad,fb)
