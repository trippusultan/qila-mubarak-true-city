section('25  ·  The Yamuna floodplain')
start('Sloped plain')
def landrow(xs,ys,gradefunc=terrain):
 old=[]
 for y in ys:
  row=[(x,y,gradefunc(x,y)-.074) for x in xs]
  if old:
   for j in range(len(xs)-1):
    face(dirt if (abs(y)<45 or abs(y+415)<60 or x_in_town(xs[j],y)) else dust,old[j],old[j+1],row[j+1],row[j])
  old=row
def x_in_town(x,y):return x< -80 and abs(y)<590
landrow(list(range(-1404,-49,12))+[-48],range(-1350,1351,10))
landrow(range(-60,580,10),range(-1340,-399,10))
landrow(range(-70,521,10),range(516,1351,12))
# Level grading under the long streets and corner wedges; top surface falls to the river bed.
def wedge(A,B,C,D1,z=GRADE-.09):face(dirt,(*A,z),(*B,z),(*C,z),(*D1,z))
wedge((-69,265),(-18,330),(110,526),(-69,527))
wedge((-62,-433),(78,-432),(34,-395),(-62,-290))
wedge((404,-427),(532,-427),(541,-249),(482,-320))
wedge((139,528),(501,351),(510,568),(138,560))
for j in range(161):
 def sand(y,t):
  bend=7*sin(y*.04)+4*sin(y*.115)+2*cos(y*.25)
  x=465+130*step01((y-296)/71)+40*step01((-y-267)/78)+t*(62+bend)
  z=-18.6+(2.85+.33*sin(11*t+y*.02)+.271*cos(y*.183))*sin(pi*t)**.7
  return x,y,z
 for k in range(10):
  y=-375+j*5
  if -258<y<299:continue
  face(dust,sand(y,k*.1),sand(y,(k+1)*.1),sand(y+5,(k+1)*.1),sand(y+5,k*.1))
# Close the bank's exposed scarp at the south and north of the river wall.
for j in range(2):
 P1,P2=((-47,-400),(498,-401)) if j==0 else ((138,522),(492,348))
 for k in range(90):
  def edge(q,v):
   x=P1[0]+q*(P2[0]-P1[0]);y=P1[1]+q*(P2[1]-P1[1])
   dy=(1 if j==0 else -1)*v
   return x,y+dy,GRADE-.093-v*(.416+.02*cos(x*.24))
  face(dirt,edge(k/90,0),edge((k+1)/90,0),edge((k+1)/90,41),edge(k/90,41))
put('Sloped plain')
start('Retaining apron')
for k in [-1,1]:
 # The moat and approach at each flanking corner.
 box(stonegrey,0,k*30.3,BED-1,51,1.34,-BED+1.06)
 box(water,0,k*35,DITCH-.08,50,9.1,.087)
box(water,0,-53,DITCH-.05,62,23,.065)
box(stonegrey,0,-65.1,BED-1,64,1.63,GRADE-BED+1.13)
box(dirt,0,-72.1,BED-.65,66,13,GRADE-BED+.594)
for k in [-1,1]:
 box(stonegrey,31.63*k,-50.18,BED-1,1.41,35,GRADE-BED+1.29)
put('Retaining apron',0,0,0,-D);put('Retaining apron',168,-362)
# Street setbacks and market paving.
start('Canal kerbs')
for j in range(20):
 x=-81.62-j*3.24
 for k in [-1,1]:
  box(rose,x,k*3.37,GRADE-.01,3.218,.72,.13)
  box(c,x,k*3.14,GRADE+.12,3.2,.18,.05)
  box(rd,x,k*16.69,GRADE-.02,3.22,.45,.18)
for y in [-5.41,5.41]:
 box(rd,-74,y,GRADE-.18,14,10.81,.22)
for x in [-66.7,-61.61]:
 for y in (34,39,44,49):box(c,x,y,grade(x,y),.55,.55,.74)
put('Canal kerbs')
# Small relief and shrub clusters retained at the moat edge.
start('Tufts')
for j in range(90):
 x=R(-1.42,1.42);y=R(-.813,.813);h=R(.068,.389);a0=R(0,tau)
 for k in (-1,1):
  u=cos(a0)*.019;v=sin(a0)*.019
  face(pick(leaf),(x-u,y-v,-.014),(x+u,y+v,-.014),(x+.17*k*sin(a0),y+.17*k*cos(a0),h))
for j in range(216):
 y=R(-291,301);x=R(-47,-32)
 if abs(y)<66:continue
 put('Tufts',x,y,GRADE-.058,R(0,tau),R(.68,1.831))
# Outer city lanes. Use non-overlapping plots instead of scattering houses into each other.
places[:]=[o for o in places if not o[1].startswith('Haveli')]
for u in range(38):
 x=-108.5-20.37*u
 for k in (-1,1):
  for j in range(25):
   if j%6==5 or u%10==9 or (j>0 and random.random()<.071):continue
   y=(29.4+j*20.31)*k
   put('Haveli '+str(random.randrange(6)),x+R(-.6,.6),y+R(-.8,.8),0,(0 if k>0 else pi)+R(-.061,.061),R(.871,1.052))
for u in range(23):
 for v in range(12):
  if u in [9,10] or v in (3,9):continue
  put('Haveli '+str(random.randrange(6)),-34+20*u,-467-20*v,0,pi*pick([0,.5,1]),R(.85,1.04))
