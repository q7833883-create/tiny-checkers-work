import os,json,urllib.request as u
import gc
gc.disable()
from functools import lru_cache
C=lru_cache(65536)
B=int.bit_count
R=range
X={(x,y):1<<((9*y+x)//2) for y in R(8) for x in R(y%2,8,2)}
N={};Q={};J={};V={};A=sum(X.values())
for (x,y),p in X.items():
 N[p]=chr(97+x)+str(y+1)
 for s in R(3):
  t=7-y if s else y
  c=7-abs(7-2*x)
  V[s,p]=165+2*(c+7-abs(7-2*y)) if s==2 else 100+c+(0,1,2,5,10,18,34,0)[t]+16*(t==0)
  q=Q[s,p]=[];j=J[s,p]=[]
  for v in (1,-1):
   if s!=2 and v!=1-2*s:continue
   for h in (1,-1):
    a=X.get((x+h,y+v));b=X.get((x+2*h,y+2*v))
    if a:q.append(a)
    if b:j.append((a,b))
Z=15<<32,15
F={z:sum(a for a,b in j) for z,j in J.items()}
def jump(L,m,k,e,l,s,p,t,h,n):
 occ=m|k|e|l
 end=True
 for a,b in J[t,p]:
  if a&(e|l) and not b&occ:
   end=False
   king=t==2 or b&Z[s]
   M=m&~p|(0 if king else b);K=k&~p|(b if king else 0)
   E=e&~a;F=l&~a;H=h+N[b];z=n+1+2*bool(a&l)
   if king and t!=2:L.append((z,H,(E,F,M,K,1-s)))
   else:jump(L,M,K,E,F,s,b,t,H,z)
 if n and end:L.append((n,h,(e,l,m,k,1-s)))
@C
def moves(m,k,e,l,s):
 L=[];U=[];o=m|k|e|l
 for w,t in ((m,s),(k,2)):
  while w:
   p=w&-w;w-=p
   if F[t,p]&(e|l):jump(L,m,k,e,l,s,p,t,N[p],0)
   if not L:
    for b in Q[t,p]:
     if not b&o:
      king=t==2 or b&Z[s]
      U.append((0,N[p]+N[b],(e,l,m&~p|(0 if king else b),k&~p|(b if king else 0),1-s)))
 return L or U
@C
def val(w,t):
 if not w:return 0
 p=w&-w
 return V[t,p]+val(w-p,t)
def side(m,k,e,l,s,o,f):
 a,b,c,d=(o<<4,o<<5,o>>4,o>>5) if s else (o>>4,o>>5,o<<4,o<<5)
 g=m|k
 mob=B(g&a)+B(g&b)+B(k&c)+B(k&d)
 E=e|l
 i,j=(E<<4,E<<5) if s else (E>>4,E>>5)
 aa,bb=(a<<4,b<<5) if s else (a>>4,b>>5)
 trapped=m&~(a|b|i&aa|j&bb)
 I,J=(l>>4,l>>5) if s else (l<<4,l<<5)
 safe=m&(15<<(5 if s else 27))&~(i&c|j&d|I&a|J&b)
 return val(m,s)+val(k,2)+(2+f//2)*mob-40*B(trapped)+(30+2*f)*B(safe),mob
@C
def ev(m,k,e,l,s):
 o=m|k|e|l;t=B(o);f=min(8,max(0,16-t));o=A^o
 v,mob=side(m,k,e,l,s,o,f)
 if not mob and not moves(m,k,e,l,s):return -20000
 return v-side(e,l,m,k,1-s,o,f)[0]+4*(100*(B(m)-B(e))+165*(B(k)-B(l)))//(3+t)
D={};K={};H={};G=None
def key(p,q,n):return p,q,n if n>320 else 0
def adj(v,i):return v+i*((v>19000)-(v< -19000))
def S(p,q,n,d,a,b,i):
 global left
 left-=1
 if left<0:raise StopIteration
 if q>=40 or n>=400:return -10
 if d<=0:return adj(ev(*p),-i)
 z=key(p,q,n);r=D.get(z);h=''
 if r:
  dep,v,g,h=r;v=adj(v,-i)
  if dep>=d and (not g or (v>=b if g==1 else v<=a)):return v
 L=moves(*p)
 if not L:return i-20000
 O=[(x==h,c,x==K.get(i),H.get(x,0),x,P) for c,x,P in L];O.sort(reverse=True)
 best=-30000;old=a
 for j,(_,c,_,_,x,P) in enumerate(O):
  t=d-1+(P[1]!=p[3]);y=0 if c else q+1
  v=a+1 if not j else -S(P,y,n+1,t-(j>=3 and d>2 and not c),-a-1,-a,i+1)
  if v>a:v=-S(P,y,n+1,t,-b,-a,i+1)
  if v>best:best=v;h=x
  if v>a:a=v
  if a>=b:
   if not c:K[i]=x;H[x]=H.get(x,0)+d*d
   break
 D[z]=d,adj(best,i),(best>=b)-(best<=old),h
 return best
def pick(g):
 global left,G
 if G!=g['game'] or len(D)>75000:D.clear();K.clear();H.clear()
 G=g['game'];s=int(g['colour']=='white');w=g['position'][:32]
 p=tuple(sum(b for b,a in zip(N,w) if a==v) for v in ('wWbB' if s else 'bBwW'))+(s,)
 L=g.get('legal_moves')
 if L is None:L=[x for c,x,P in moves(*p)]
 h=L[0]
 if len(L)>1:
  left=25000+12000*(w.count('.')>22);q=g['no_capture_plies'];n=g['plies']
  try:
   v=0
   for d in R(1,64):
    a,b=v-32,v+32
    v=S(p,q,n,d,a,b,0)
    if v<=a or v>=b:v=S(p,q,n,d,-30000,30000,0)
    h=D.get(key(p,q,n),(L[0],))[-1]
  except StopIteration:pass
 return h if h in L else L[0]
def post(path,data):
 return json.load(u.urlopen(u.Request(os.environ['MAKEFUN_ENV_URL']+path,json.dumps(data).encode(),{'Content-Type':'application/json'})))
if __name__=='__main__':
 while (g:=post('/game',{}))['status']!='done':
  while g['status']=='your_move':g=post('/move',dict(game=g['game'],move=pick(g)))
