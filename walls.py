start('Merlon')
batt(b,0,0,0,1.88,2.1,.72);box(dk,0,-.371,.52,.12,.02,.76)
start('Red bastion')
lat(a,0,0,0,[(13.9,BED-.3),(11,12),(11.4,12.14),(11.4,12.52),(11,12.8),(11,15.9),(11.6,RUN-.46),(11.6,RUN),(0,RUN)],12)
for i in range(12):
 j=len(F)
 for x in [-2.5,-.84,.84,2.5]:batt(b,x,-10.96,RUN,1.62,2,.68)
 rot(j,r=i*pi/6)
kiosk(b,0,0,RUN,3.4)
start('River burj')
lat(a,0,0,0,[(10,-19),(8,.2),(8.6,.6),(8.6,.96),(0,.96)],8)

start('Circuit')
outline=[(0,0),(0,-296),(57,-362),(390,-362),(466,-279),(466,323),(120,497),(40,359),(0,306),(0,0)]
# Interior surface with true openings for the shaft, reservoir and two stairs.
def section_at(y):
 xs=[x0+(x1-x0)*(y-y0)/(y1-y0) for (x0,y0),(x1,y1) in zip(outline,outline[1:]) if min(y0,y1)<=y<=max(y0,y1) and y1!=y0]
 return min(xs),max(xs)
cuts=sorted(set([pt[1] for pt in outline]+[304.45,311.95,318.05,336.95]))
for y,Y in zip(cuts,cuts[1:]):
 x,u=section_at(y);X,U=section_at(Y)
 mid=(y+Y)*.5
 if 304.45<mid<336.95:
  l,r=(215.25,222.75) if mid<311.95 else (197.05,222.05) if mid<318.05 else (215.95,222.05)
  face(dirt,(x,y,-.09),(l,y,-.09),(l,Y,-.09),(X,Y,-.09))
  face(dirt,(r,y,-.09),(u,y,-.09),(U,Y,-.09),(r,Y,-.09))
 else:face(dirt,(x,y,-.09),(u,y,-.09),(U,Y,-.09),(X,Y,-.09))
def wall(p,q,h=RUN,th=THICK,waterway=True):
 x,y=p;u,v=q;r=atan2(v-y,u-x);L=hypot(v-y,u-x);j=len(F)
 if waterway or h<3:
  mouldedWall(L,h,h<3)
 else:
  box(a,0,0,BED-.75,L,th,h-BED+.75)
  for hh,ext,H,mt in [(h-3.7,.35,.38,b),(h-3.28,.39,.21,c),(h-1.2,.36,.3,b),(h-.93,.94,.51,b),(h-.4,1.1,.15,c),(h-.25,.98,.31,b)]:
   box(mt,0,0,hh,L,th+ext,H)
 if waterway:
  dh=.0023*sin(3*r+.19)
  box(water,0,-16.44,DITCH-.085,L+15,26.74,.085+dh)
  box(stonegrey,0,-29.98,BED-.15,L+7,1.22,10.91+dh)
  box(dirt,0,-50,BED-.3,L+11,39.54,10.9+dh)
 rot(j,(x+u)/2,(y+v)/2,r)
 if h>3:line('Merlon',p,q,1.91,h,-th/2+.38)
for k,(p,q) in enumerate(zip(outline,outline[1:])):
 riv=k==4
 if k==0:wall((0,-24),q)
 elif q==(0,0):wall(p,(0,24))
 elif k==2:wall(p,(144,-362));wall((192,-362),q)
 else:wall(p,q,1.05 if riv else RUN,THICK,not riv)
 if k not in (0,4,5):put('Red bastion',*p)
 if not riv:
  for j in range(1,round(dist(p,q)/116)):
   t=j/round(dist(p,q)/116);X=p[0]*(1-t)+t*q[0];Y=p[1]*(1-t)+t*q[1]
   if abs(X-168)>26 or Y>-340:put('Red bastion',X,Y)
put('Circuit')
start('Barbican turrets')
lat(a,0,0,0,[(6.6,BED-.2),(5.1,9.2),(5.4,9.53),(5.4,9.81),(0,9.81)],12)
for i in range(20):
 j=len(F);batt(b,0,-4.98,9.81,1.56,1.64,.45);rot(j,r=i*pi/10)
kiosk(b,0,0,9.8,2.49)
start('Portal')
gatehouse()
box(rd,0,-20,BED-.2,56,43,.22-BED)
wall((-29,-41),(29,-41),9.75,4,False)
wall((29,-41),(29,0),9.75,4,False)
wall((-29,-41),(-29,-26.658),9.75,4,False)
wall((-29,-19.342),(-29,0),9.75,4,False)
arch(b,-29,-23,0,7.316,5.76,3.62,12.192,4.11,0,c,True)
for u in (-1,1):
 box(b,-29,-23+u*4.46,0,4.26,1.63,12.192)
 for k in (-1,1):
  x=-29+2.16*k
  cyl(b,x,-23+4.38*u,0,.28,14.33,12)
  for h in (.44,5.67,9.56,12.04,14.21):cyl(c,x,-23+4.38*u,h,.394,.149)
  dome(b,x,-23+4.38*u,14.351,.387,.58)
 box(c,-29+2*u,-23,11.86,.65,10.58,.21)
for i in range(6):batt(b,-29,-27.21+i*1.68,12.19,1.68,1.39,.65,True)
for side in (-1,1):
 for i in range(6):
  xx=-22+8.8*i
  for z,t,m in [(0,.48,b),(6.01,.22,c),(8.61,.14,c)]:box(m,xx,-39,z,8.8,.45,t)
  arch(b,xx,-38.5,0,6.93,3.7,2.08,8.48,.91,0,c)
  for k in (-1,1):box(b,xx+3.93*k,-38.56,0,.95,1.45,8.48)
 break
box(rd,-44,-23,-2,37,10,2.067)
box(rd,-57,-32.52,-6,10,10.14,6.064)
for v in [-1,1]:
 box(b,-39 if v<0 else -44,-23+v*4.8,0,27 if v<0 else 37,.54,.89)
 box(b,-57+4.8*v,-31,-.2,.55,7.6,1.08)
box(a,-57,-23,-9,9.87,9.8,9.01)
for u in [-36,-47]:box(a,u,-23,-9,1.8,9.6,9.02)
# move component instances to the two independent gates
gateparts=[i for i in places if i[1]=='Merlon' and i[4]==9.75]
for it in gateparts:places.remove(it)
for name,x,y,r in [('Lahori Darwaza',0,0,-D),('Delhi Darwaza',168,-362,0)]:
 section(name)
 put('Portal',x,y,0,r)
 for _,n,u,v,z,rr,ss,_ in gateparts:put(n,x+u*cos(r)-v*sin(r),y+u*sin(r)+v*cos(r),z,rr+r,ss)
 for u in [-29,29]:put('Barbican turrets',x+u*cos(r)+41*sin(r),y+u*sin(r)-41*cos(r))
section('02  ·  Chandni Chowk and Yamuna')
start('Floodplain')
box(dirt,0,0,-27,5000,5000,7)
box(water,745,25,RIVER-.12,608,3500,.12)
for sign in [-1,1]:
 box(b,-478,sign*2.75,GRADE-.24,800,.56,.58);box(rd,-478,sign*10,GRADE-.14,800,14,.15)
box(water,-478,0,GRADE-.07,800,5.1,.24)
# Adjacent Salimgarh silhouette
poly=[(221,499),(494,375),(539,558),(221,499)]
for p,q in zip(poly,poly[1:]):
 wall(p,q,7,5,False);put('Red bastion',*p,-8)
 face(dirt,(*p,-1),(*q,-1),(450,501,-1))
put('Floodplain')
for i in range(6):
 start('Haveli '+str(i))
 h=R(4,10);m=pick([iv,a,iv,c,b])
 for x,y,L,T in [(-6,0,4,15),(6,0,4,15),(0,5,9,5),(0,-5.5,9,4)]:
  box(rd,x,y,-.81,L,T,.93)
  for s in [-1,1]:
   box(m,x+s*(L-.34)/2,y,.11,.34,T,h-.1)
   v=y+s*(T-.34)/2
   for u in [-1,1]:box(m,x+u*(L*.25+.32),v,.12,L*.5-.64,.34,h-.11)
   box(m,x,v,2.41,1.29,.34,h-2.41)
   box(b,x,v+s*.13,2.38,1.71,.52,.19)
   box(wood,x+1.21*u,v-s*.37,.18,.14,.76,1.99)
  box(b,x,y,h,L+.55,T+.55,.35)
  for sign in [-1,1]:box(m,x,y+sign*(T-.3)/2,h+.35,L,.3,.8)
 for x in range(-6,7,3):
  for z in [h-2.7]:
   box(wood,x,-7.55,max(2.61,z),1.44,.19,1.88);box(b,x,-7.69,z+1.82,2.1,.74,.2)
 if i%3==0:kiosk(m,4,-4,h+1,1.93)
for i in range(1450):
 x=R(-890,-97);y=R(-655,655)
 if abs(y)>30:put('Haveli '+str(i%6),x,y,0,R(-.25,.25),R(.75,1.37))
for i in range(500):put('Haveli '+str(i%6),R(-78,440),R(-886,-455),0,R(-.2,.2))
for i in range(45):
 for sign in [-1,1]:put('Haveli '+str(i%6),-104-17*i,sign*28,0,0 if sign==1 else pi)
