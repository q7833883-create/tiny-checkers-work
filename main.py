import os,json,urllib.request
from functools import lru_cache
from collections import defaultdict
cache=lru_cache(24000)
S={}
N={}
W=[{}, {}, {}]
for rk in range(8):
 for cl in range(4):
  x=2*cl+rk%2
  bit=1<<((9*rk+1)//2+cl)
  S[x,rk]=bit
  N[bit]=chr(97+x)+str(rk+1)
  ctr=7-abs(7-2*x)
  for sd in (0,1):
   r=7-rk if sd else rk
   W[sd][bit]=100+(0,1,2,5,10,18,34,0)[r]+ctr+(16 if r==0 else 0)
  W[2][bit]=165+2*ctr+2*(7-abs(7-2*rk))
B=sum(N)
T=[]
for dx,dy,n in [(1,1,5),(-1,1,4),(-1,-1,-5),(1,-1,-4)]:
 def mask(di):
  return sum(bit for (x,y),bit in S.items() if (x+di*dx,y+di*dy) in S)
 T.append((n,mask(1),mask(2)))
A=[T,T[2:]+T[:2]]
C=[sum(list(N)[-4:]),15]
bc=int.bit_count
def sh(z,n):
 return z<<n if n>=0 else z>>-n
@cache
def G(P):
 men,kg,e,f,sd=P
 E=e|f
 F=B^(men|kg|E)
 M=[]
 ds=A[sd]
 def fin(src,dst,t,pt):
  K=src&kg or dst&C[sd]
  ch=(e&~t,f&~t,(men&~src)|(0 if K else dst),(kg&~src)|(dst if K else 0),1-sd)
  M.append((bc(t)+2*bc(t&f),pt,ch))
 def ex(src,at,t,pt,fr):
  if src&kg or not at&C[sd]:
   mo=False
   for n,_,mk in (ds if src&kg else ds[:2]):
    if at&mk:
     mi=sh(at,n)
     dst=sh(mi,n)
     if mi&E&~t and dst&fr:
      mo=True
      ex(src,dst,t|mi,pt+(dst,),fr|mi)
   if mo:return
  fin(src,at,t,pt)
 for i,(n,_,mk) in enumerate(ds):
  st=(kg|(men if i<2 else 0))&mk&sh(E,-n)&sh(F,-2*n)
  while st:
   b=st&-st
   st-=b
   mi=sh(b,n)
   dst=sh(mi,n)
   ex(b,dst,mi,(b,dst),F|b|mi)
 if M:return M
 for i,(n,mk,_) in enumerate(ds):
  st=(kg|(men if i<2 else 0))&mk&sh(F,-n)
  while st:
   b=st&-st
   st-=b
   dst=sh(b,n)
   fin(b,dst,0,(b,dst))
 return M
@cache
def V(z,ty):
 if not z:return 0
 b=z&-z
 return W[ty][b]+V(z-b,ty)
@cache
def leaf(P):
 m,k,e,f,s=P
 F=B^(m|k|e|f)
 own=opp=0
 for i,(n,step,jump) in enumerate(A[s]):
  u=k|(m if i<2 else 0)
  if u&jump&sh(e|f,-n)&sh(F,-2*n):return None
  z=step&sh(F,-n)
  own+=bc(u&z)
  opp+=bc((f|(e if i>=2 else 0))&z)
 if not own:return -20000
 mat=100*(bc(m)-bc(e))+165*(bc(k)-bc(f))
 return V(m,s)+V(k,2)-V(e,1-s)-V(f,2)+4*mat//(3+bc(m|k|e|f))+2*(own-opp)
def pa(po):
 ps,sd,qt=po.split()
 od='bBwW' if sd=='b' else 'wWbB'
 return tuple(sum(b for b,c in zip(N,ps) if c==p) for p in od)+(int(sd=='w'),),int(qt)
tt={}
last=0
def pick(gm):
 global last
 if last!=gm["game"] or len(tt)>75000:tt.clear()
 last=gm["game"]
 L=gm['legal_moves']
 if len(L)==1:return L[0]
 P,qt=pa(gm['position'])
 nd=0
 lim=11000+4000*(bc(P[0]|P[1]|P[2]|P[3])<10)
 ks={}
 H=defaultdict(int)
 def ab(p,d,a,b,q,l):
  nonlocal nd
  nd+=1
  if nd>lim:raise OverflowError
  if q==40:return 0
  key=p,q,l+gm["plies"] if l+gm["plies"]>320 else 0
  en=tt.get(key)
  pr=None
  if en:
   dp,sc,fl,pr=en
   if abs(sc)>19000:sc+=l if sc<0 else -l
   if dp>=d and (not fl or fl==1 and sc>=b or fl==-1 and sc<=a):return sc
  if not d and gm['plies']+l<400:
   v=leaf(p)
   if v is not None:return v+l if v==-20000 else v
  M=G(p)
  if not M:return -20000+l
  if gm['plies']+l>=400:return 0
  a0=a
  hi=-30000
  for j,(cp,pt,ch) in enumerate(sorted(M,key=lambda m:(m[1]==pr,m[0],m[1]==ks.get(l),H.get(m[1],0)),reverse=True)):
   h=max(0,d-1)+(len(M)==1 and d>1 and cp!=0)
   t=0 if cp else q+1
   r=j>2 and d>2 and not cp
   if r:sc=-ab(ch,h-1,-a-1,-a,t,l+1)
   if not r or sc>a:sc=-ab(ch,h,-b,-a,t,l+1)
   if sc>hi:hi,mv=sc,pt
   a=max(a,sc)
   if a>=b:
    if not cp:ks[l]=pt
    H[pt]+=d*d
    break
  v=hi
  if abs(hi)>19000:v+=l if hi>0 else -l
  tt[key]=d,v,int(hi>=b)-int(hi<=a0),mv
  return hi
 try:
  for d in range(1,64):
   sc=ab(P,d,-30000,30000,qt,0)
   pt=tt[P,qt,gm["plies"] if gm["plies"]>320 else 0][3]
   if abs(sc)>19000:break
 except OverflowError:pass
 return ''.join(N[b] for b in pt)
def post(route,body):
 req=urllib.request.Request(os.environ['MAKEFUN_ENV_URL']+'/'+route,json.dumps(body).encode(),{'Content-Type':'application/json'})
 with urllib.request.urlopen(req) as res:return json.load(res)
if __name__=='__main__':
 while (g:=post('game',{}))['status']!='done':
  while g['status']=='your_move':g=post('move',{"game":g["game"],"move":pick(g)})
