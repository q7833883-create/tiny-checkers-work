from functools import lru_cache
import os,json,gc,urllib.request as u
gc.disable()
C=lru_cache(32768)
N=int.bit_count
B={}
S={}
V=[{},{},{}]
for r in range(8):
 for x in range(r%2,8,2):
  b=B[x,r]=1<<((9*r+x)//2)
  S[b]=chr(97+x)+str(r+1)
  c=7-abs(7-2*x)
  for s,h in enumerate((r,7-r)):
   V[s][b]=100+(0,1,2,5,10,18,34,0)[h]+c+16*(h==0)
  V[2][b]=165+2*(c+7-abs(7-2*r))
U=sum(S)
R=[sum(b for (x,y),b in B.items() if y==r) for r in (7,0,6,1)]
D=((4,5),(-4,-5))
def sh(b,d):return b<<d if d>0 else b>>-d
@C
def gen(p):
 m,k,e,f,s=p
 a=m|k
 t=e|f
 z=U^(a|t)
 out=[]
 def jump(b,h,v,w,path,n):
  more=0
  for d in ds:
   j=sh(b,d)
   l=sh(j,d)
   if j&v and l&w:
    more=1
    jump(l,h,v^j,w^b^j^l,path+S[l],n+1+2*bool(f&j))
  if not more or b&R[s] and not h:
   out.append((n,path,(e&v,f&v,(m&~i)|(b if not h and not b&R[s] else 0),(k&~i)|(b if h or b&R[s] else 0),1-s)))
 for cap in (1,0):
  for d in D[s]+D[1-s]:
   v=a if d in D[s] else k
   v&=sh((t&sh(z,-d)) if cap else z,-d)
   while v:
    i=v&-v
    v-=i
    j=sh(i,d)
    h=i&k
    if cap:
     l=sh(j,d)
     ds=D[s]+D[1-s] if h else D[s]
     jump(l,h,t^j,z^i^j^l,S[i]+S[l],1+2*bool(f&j))
    else:
     crown=h or j&R[s]
     out.append((0,S[i]+S[j],(e,f,(m&~i)|(0 if crown else j),(k&~i)|(j if crown else 0),1-s)))
  if out:break
 del jump
 return out
@C
def val(b,s):
 if not b:return 0
 i=b&-b
 return V[s][i]+val(b-i,s)
def side(m,k,e,f,s,z):
 free=mob=hit=cap=0
 for d in D[s]+D[1-s]:
  a=m|k if d in D[s] else k
  j=sh(z,-d)
  q=a&j
  mob+=N(q)
  v=a&sh((e|f)&j,-d)
  free|=q|v
  hit|=sh(v,d)
  cap|=v
 return val(m,s)+val(k,2)+2*mob*(not cap)-40*N(m&~free)-30*N(hit&e&R[3-s])
@C
def ev(p):
 m,k,e,f,s=p
 z=U^(m|k|e|f)
 a=100*(N(m)-N(e))+165*(N(k)-N(f))
 return side(m,k,e,f,s,z)-side(e,f,m,k,1-s,z)+4*a//(35-N(z))+30*(N(m&R[2+s])-N(e&R[3-s]))
T={}
H={}
K={}
gid=None
def search(p,d,a,b,q,l,i,G=gen,E=ev,get=T.get):
 global n
 n-=1
 if n<0:raise OverflowError
 if q==40:return 0
 M=G(p)
 if not M:return i-20000
 if l==400:return 0
 if d<=0 and not M[0][0]:return E(p)
 key=p,q,l if l>320 else 0
 t=get(key)
 best=-30000
 old=a
 move=None
 if t:
  dep,v,flag,move=t
  v-=i*((v>19000)-(v< -19000))
  if dep>=d and (not flag or (v>=b if flag==1 else v<=a)):return v
 killer=K.get(i)
 for j,(c,h,u) in enumerate(sorted(M,key=lambda x:(x[1]==move,x[0],x[1]==killer,H.get(x[1],0)),reverse=True)):
  f=d-1+(p[3]!=u[1])
  z=0 if c else q+1
  if j:v=-search(u,f-(not c and j>=3 and d>2),-a-1,-a,z,l+1,i+1)
  if not j or v>a:v=-search(u,f,-b,-a,z,l+1,i+1)
  if v>best:best,path=v,h
  if v>a:a=v
  if a>=b:
   if not c:K[i]=h;H[h]=H.get(h,0)+d*d
   break
 T[key]=d,best+i*((best>19000)-(best< -19000)),(best>=b)-(best<=old),path
 return best
def pick(g):
 global gid,n
 if gid!=g['game'] or len(T)>75000:T.clear();H.clear();K.clear();gid=g['game']
 moves=g['legal_moves']
 if len(moves)==1:return moves[0]
 board,s,q=g['position'].split()
 s=int(s=='w')
 p=tuple(sum(b for b,t in zip(S,board) if t==v) for v in ('wWbB' if s else 'bBwW'))+(s,)
 q=int(q);l=g['plies']
 n=12000+6000*(sum(map(N,p[:4]))<10)
 h=moves[0]
 try:
  for d in range(1,64):
   search(p,d,-30000,30000,q,l,0)
   h=T[p,q,l if l>320 else 0][3]
 except OverflowError:pass
 return h
def post(k,v):
 return json.load(u.urlopen(os.environ['MAKEFUN_ENV_URL']+'/'+k,json.dumps(v).encode()))
if __name__=='__main__':
 while (g:=post('game',{}))['status']!='done':
  while g['status']=='your_move':g=post('move',dict(game=g['game'],move=pick(g)))
