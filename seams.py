# Rebuild the curtains in world metres after the forecourt registration.
# The north corner is the registered vertex, not the extrapolated road offset.
# Stair runs and the masonry joint pattern are illustrative.
def join_circuit():
 section('01  ·  City walls')
 perimeter=[(station(x),y) for x,y in outline]
 edges=list(zip(perimeter,perimeter[1:]))
 def bearing(p,q):return atan2(q[1]-p[1],q[0]-p[0])
 def at(y):
  xs=[x+(X-x)*(y-Y)/(V-Y) for (x,Y),(X,V) in edges if Y!=V and min(Y,V)<=y<=max(Y,V)]
  return min(xs),max(xs)
 def floor(x,X,y,u,U,Y):
  face(dirt,(x,y,-.09),(X,y,-.09),(U,Y,-.09),(u,Y,-.09))
 start('Circuit')
 for y,Y in zip(cuts,cuts[1:]):
  x,u=at(y);X,U=at(Y);mid=(y+Y)*.5
  if 304.45<mid<336.95:
   l,r=(250.25,257.75) if mid<311.95 else (232.05,257.05) if mid<318.05 else (250.95,257.05)
   floor(x,l,y,X,l,Y);floor(r,u,y,r,U,Y)
  else:floor(x,u,y,X,U,Y)
 places[:]=[o for o in places if not (o[1]=='Merlon' and o[4]==RUN)]
 # Replace the old positions of intermediate towers on the two angled northern runs.
 for i,o in enumerate(places):
  gr,n,x,y,z,rr,s0,k=o
  if n=='Red bastion' and z==0 and 360<y<496:
   places[i]=(gr,n,at(y)[1],y,z,rr,s0,k)
 stair_ends=[]
 def straight(p,q,river=False,stairs=False):
  ang=bearing(p,q);L=dist(p,q)
  x=(p[0]+q[0])/2;y=(p[1]+q[1])/2
  j=len(F);mouldedWall(L,1.05 if river else RUN,river)
  if not river:
   if stairs:
    # Interrupt both parapet and coping at the upper landing only.
    for ar in (F,A,UVs):del ar[-12:]
    for sign in [-1,1]:
     for m,width,h,dz in [(b,.39,.82,0),(c,.48,.09,.82)]:
      box(m,sign*(L+3.12)*.25,THICK*.5-.18,RUN+dz,(L-3.12)/2,width,h)
    stair_ends.append((x,y,ang))
   # Bond lines on the high revetment. Depth tracks the actual batter.
   for j0 in range(16):
    h=-11.72+1.47*j0
    depth=THICK*.5+(BEARING-THICK)*.5*max(0,(RUN-5.33-h)/(RUN-5.33-BED-.31))
    box(rose,0,-depth,h,L,.027,.024)
   for h,th,mt in [(RUN-4.86,.06,c),(RUN-4.68,.034,rose),(RUN-1.98,.035,rose)]:
    box(mt,0,-THICK*.5-.024,h,L,.089,th)
   box(water,0,-16.44,DITCH-.086,L,26.74,.086)
   box(stonegrey,0,-29.98,BED-.15,L,1.22,10.91)
   box(rose,0,-29.98,GRADE-.08,L,1.46,.162)
   box(dirt,0,-50,BED-.3,L,39.54,10.9)
   line('Merlon',p,q,1.91,RUN,-THICK/2+.38)
  rot(j,x,y,ang)
 for i,(p,q) in enumerate(edges):
  if i==0:straight((0,-24),q,stairs=True)
  elif i==8:straight(p,(0,24),stairs=True)
  elif i==2:straight(p,(179,-362));straight((227,-362),(314,-362),stairs=True);straight((314,-362),q)
  elif i==5:
   theta=bearing(p,q)
   startpt=p[0]+7.7*cos(theta),p[1]+7.7*sin(theta)
   # Local transition from the city parapet to the lower riverfront. End at the masonry gallery.
   def changept(d):return p[0]+d*cos(theta),p[1]+d*sin(theta)
   def drop(d):return 7.62*max(0,min(1,(86-d)/41))
   for d,e in [(7.7,45),(45,86)]:
    f0=len(F);i0=len(places)
    straight(changept(d),changept(e))
    for j in range(f0,len(F)):
     F[j]=tuple((x,y,z-drop((x-p[0])*cos(theta)+(y-p[1])*sin(theta))*min(1,max(0,z/11.5))) for x,y,z in F[j])
    for j in range(i0,len(places)):
     gr,n,x,y,z,r,ss,k=places[j]
     places[j]=gr,n,x,y,z-drop((x-p[0])*cos(theta)+(y-p[1])*sin(theta)),r,ss,k
   straight(changept(86),q)
   mark=len(F)
   box(water,3.98,-16.44,DITCH-.088,8.12,26.74,.088)
   box(stonegrey,3.98,-29.98,BED-.15,8.12,1.22,10.91)
   box(dirt,3.98,-50,BED-.3,8.12,39.54,10.9)
   rot(mark,*p,theta)
  else:straight(p,q,i==4)
 # Each exposed joint of the counterscarp is an annular sector.
 # Fan joins take the exact same normals as the incoming and outgoing edges.
 for i in [1,2,3,6,7,8]:
  X,Y=perimeter[i]
  t=bearing(*edges[i-1])-D;opening=(bearing(*edges[i])-D-t+pi)%tau-pi
  if opening<=0:continue
  count=ceil(opening/.064)
  def point(q,r,z):return X+r*cos(q),Y+r*sin(q),z
  for k in range(count):
   p=t+k*opening/count;q=t+(k+1)*opening/count
   for mt,r,s,z in [(water,3.07,29.81,DITCH),(rose,29.25,30.71,GRADE+.082),(dirt,30.23,69.77,GRADE-.04)]:
    face(mt,point(p,r,z),point(p,s,z),point(q,s,z),point(q,r,z))
   for mt,r,z,Z in [(stonegrey,29.37,BED-.15,GRADE+.01),(rose,29.25,GRADE-.08,GRADE+.082)]:
    face(mt,point(p,r,z),point(q,r,z),point(q,r,Z),point(p,r,Z))
  assert dist(point(q,29.37,0),point(bearing(*edges[i])-D,29.37,0))<1.e-6
 # Seal exposed end sections at the two river turns with stepped masonry.
 for i in (4,5):
  X,Y=perimeter[i]
  for radius,z0,z1,mt in [(8.45,RIVER-2,-1.2,a),(8.66,-1.2,-1,b),(8.43,-1,.48,a),(8.55,.48,.69,b)]:
   cyl(mt,X,Y,z0,radius,z1-z0,8)
 # Use one local stair mesh at three independent clear landings.
 start('Curtain | stepped ascent')
 height=RUN+.015+.09
 for i in range(96):
  h=height*(i+1)/96-.09;u=-i*.308
  box(a,u,7.44,-.12,.309,2.78,h+.11)
  box(rd,u-.014,7.44,h-.039,.335,2.76,.039)
  box(b,u,8.83,h-.09,.312,.31,.61)
  box(c,u,8.83,h+.52,.318,.36,.061)
  if i>7:box(b,u,6.08,h-.1,.317,.25,.49)
 box(a,1.39,6.52,-.13,2.8,4.37,RUN+.095)
 box(rd,1.39,6.52,RUN-.04,2.81,4.37,.055)
 box(b,2.73,6.62,RUN,.31,4.28,.84)
 box(b,1.42,8.8,RUN,2.91,.31,.84)
 for X,Y,r in stair_ends:put('Curtain | stepped ascent',X,Y,0,r)
 # Bridge from Delhi's elbow to the road. Both edges meet the old landing
 # at y=-399.5 and the southern plain at y=-439.
 start('Delhi | graded crossing')
 for i in range(24):
  def edge(q,u,h):
   start_z=.057
   return (146+u,-399.42-q*39.58,start_z+(GRADE-start_z)*q+h)
  for u,v,h,H,mt in [(-5,5,-1.34,0,rd),(-5,-4.62,0,.72,b),(4.62,5,0,.72,b),(-5.09,-4.53,.72,.803,c),(4.53,5.09,.72,.803,c)]:
   j=len(F)
   box(mt,(u+v)*.5,0,h,v-u,1,H-h)
   for f in range(j,len(F)):F[f]=tuple(edge((i+.5-y)/24,x,z) for x,y,z in F[f])
 for i in range(6):
  x,y,z=edge((i+.35)/6,0,-1.18)
  box(a,x,y,BED,9.68,1.99,z-BED)
  box(b,x,y,z-.73,10.1,2.56,.62)
 put('Delhi | graded crossing')
 # Dressed stacked plinth mouldings, aligned to the existing 12-sided profile.
 start('Tower | plinth mouldings')
 for h,r in [(-11.6,13.58),(-3.98,12.74),(11.27,11.1),(13.5,11.02),(15.41,11.02)]:
  lat(b,0,0,h,[(r-.28,0),(r+.08,.07),(r+.12,.13),(r+.12,.25),(r+.033,.29),(r-.28,.34)],12)
  lat(c,0,0,h+.127,[(r+.123,0),(r+.123,.041)],12)
 for i in range(12):
  j=len(F)
  for u in [-1.365,1.365]:
   frame(rose,u,-10.658,13.91,2.55,1.29,.069,.102)
   frame(b,u,-10.67,14.038,2.296,1.026,.052,.117)
  rot(j,r=i*pi/6)
 for gr,n,x,y,z,r,s0,k in places[:]:
  if n=='Red bastion':put('Tower | plinth mouldings',x,y,z,r)
 assert all(any(o[1]=='Red bastion' and dist(o[2:4],perimeter[i])<.01 for o in places) for i in [1,2,3,6,7,8])
join_circuit()
