section('16  ·  Procession and streets')
start('Outer approach')
box(rd,-51,57,-1.368,32,9,1.4)
for sg in (-1,1):
 box(b,-51,57+4.44*sg,-1.42,32,.38,2.07)
 box(c,-51,57+4.44*sg,.65,32,.5,.131)
 for i in range(9):
  x=-66.5+i*3.86
  box(b,x,57+4.44*sg,-.04,.59,.59,.97)
  box(c,x,57+4.44*sg,.92,.71,.71,.142)
for x in [-64,-57,-50,-43,-36]:
 box(a,x,57,BED-1,2.44,8.96,-BED+.21)
 box(b,x,57,-1.97,3.52,9.25,.68)
box(rd,-67,30,-2.069,12,62,2.112)
box(rd,-55,0,-4.067,33,16,4.115)
# a retaining face and a second water edge around the projecting barbican
box(a,-43,0,-8.7,1.1,59,8.78)
for k in [-1,1]:
 box(rd,-32,k*29,-8.6,20,1.67,8.64)
for x in [-58,-48,-37]:
 for y in [-15,-9]:box(b,x,y,-.02,.6,.6,.72);cyl(c,x,y,.7,.34,.21)
put('Outer approach')
for j in range(21):
 x=-23+R(-2.8,2.8);y=R(31,54)
 put('Attendant'+str(j%10),x,y,.07,pi if j%2 else 0,R(.92,1.11),2 if j%4==0 else 1)
for j in range(54):
 x=R(-66,-38);y=R(54,60)
 put('Attendant'+str(j%10),x,y,.04,D if j%2 else -D,R(.92,1.11),1)
for j in range(33):
 x=R(-36,-12);y=R(-25,23)
 if abs(y)<4.6:y+=5.5 if y>0 else -5.5
 put('Attendant'+str(j%10),x,y,.021,R(0,tau),R(.9,1.08),2)
for j in range(4):
 tree(-48-j*1.7,-24-j*7,False,.99)
for j in range(26):
 tree(-42,78+8*j,False,.87);tree(-40,-68-8*j,False,1.14)
start('Canopies')
for i in range(5):
 x=5*i
 for u in [-2,2]:
  for v in [-1.5,1.5]:cyl(wood,x+u,v,0,.052,2.64,8)
 m=pick([silk[5],silk[3],silk[6],silk[9]])
 for j in range(12):
  t=x-2.25+j*.375
  for side in [-1,1]:
   face(m if j%2==0 else iv,(t,0,3.21),(t+.375,0,3.21),(t+.375,side*1.97,2.57),(t,side*1.97,2.57))
   face(m,(t,side*1.97,2.57),(t+.375,side*1.97,2.57),(t+.18,side*1.97,2.29))
 box(wood,x,0,0,4,1,.91)
 for j in range(13):
  cyl(pick(silk),x+j*.27-1.66,0,.92,.13,R(.21,.41),8)
for j in range(10):
 for u in [-1,1]:put('Canopies',-111-j*26,u*16,0,0)
for j in range(1,6):put('Canopies',-76,68+j*24,0,D)
section('17  ·  Embellishment')
start('Chandeliers and display')
for h in [6.91,7.27]:cyl(cu,0,0,h,.35,.052,12)
for i in range(8):rod(g,(cos(i*pi/4)*.31,sin(i*pi/4)*.31,6.93),(cos(i*pi/4)*.31,sin(i*pi/4)*.31,7.29),.016)
fin(0,0,7.3,.34)
for k in [-1,1]:
 y=k*3.973
 for x in [-1.967]:
  box(b,x,y,0,.53,.51,4.34)
  for h in [.43,2.21,2.39,4.01]:box(c,x,y,h,.63,.58,.146)
  for t in [-1,1]:cyl(c,x+t*.23,y-k*.26,.44,.068,1.87)
 for j in range(3):
  for x in [-1.41,1.41]:cyl(g,x,4.49*k,.58+.14*j,.332,.029,16)
 for j in range(4):
  x=j*.65-.91
  cyl(wood,x,k*4.93,1.39,.27,.071,12,.31)
  cyl([ruby,g,ja,iv][j],x,k*4.93,1.461,.29,.17,16,.046)
 for x in [-1.55,1.55]:
  cyl(g,x,k*4.48,2.6,.012,1.34);oval(cu,x,k*4.49,2.46,.119,.119,.215,12)
 for u in [-1,1]:
  for j in range(7):
   x=.68+u*.78+j*.085
   box(wood,x,k*6.09,2.01,.047,.33,.046)
 box(sc,0,k*6.93,2.55,1.76,.051,1.6,True)
 box(b,0,k*6.22,8.1,4.38,4.51,.29)
 box(iv,0,k*4.2,8.18,4.39,.33,.55)
for i in range(16):put('Chandeliers and display',11+i*4.375+(9 if i>=8 else 0))
start('Pierced screen')
for i in range(13):
 for j in range(10):
  u=i*.176;v=j*.171
  for s in [-1,1]:
   rod(w,(0,u,v),(0,u+.176,v+.171),.015,n=4) if s==1 else rod(w,(0,u+.176,v),(0,u,v+.171),.015,n=4)
for y in [33,36,39,46,49,52]:put('Pierced screen',460.18,y,1.81)

start('Pavilion frieze')
for k in [-1,1]:
 box(w,k*7.18,0,8.97,.34,27.42,.56)
 box(g,k*7.18,0,9.51,.39,27.46,.057)
 for j in range(49):
  y=(j-24)*.55;batt(w,k*7.16,y,9.54,.55,.43,.23,True)
  box(g,k*7.355,y,9.19,.042,.29,.064)
 for j in range(26):batt(w,(j-12.5)*.543,k*13.71,9.04,.53,.47,.24)
# superseded by the measured Khas cornice
start('Lotus relief')
for j in range(8):
 a0=j*pi/4;u=.17*cos(a0);v=.17*sin(a0)
 face(iv,(0,-.016,0),(u*.52-.22*v,-.043,v*.52+.22*u),(u,-.023,v),(u*.52+.22*v,-.043,v*.52-.22*u))
oval(w,0,-.041,0,.037,.023,.037,6)
for y in [-4.04,0,4.04]:
 for k in [-1,1]:
  put('Lotus relief',411.4-.033*(y+1.42*k),129+y+1.42*k,1.39,D+.033,.91)
  put('Lotus relief',411.32-.033*(y+1.21*k),129+y+1.21*k,6.18,D+.033,1.51)
for y in [-6.06,-2.02,2.02,6.06]:
 for j in range(3):put('Lotus relief',411.31-y*.033,129+y,2.46+j*.5,D+.033)
start('Town on the far bank')
for i in range(43):
 x=R(934,1045);y=R(-680,680)
 R(4,8)
def shore(y):return 899+39*sin(.009*y+.2)+8*sin(.043*y)+3.2*sin(.129*y)+2.7*sin(.242*y)
def floodrow(y):
 x=shore(y)
 return [(x-13,y,-12.6),(x+9,y,-11.31),(x+21,y,-10.8+.38*cos(.058*y)),(x+35,y,-9.92),(x+51,y,-9.1+.35*cos(.064*y)),(x+80,y,-7.48),(1050,y,-.45),(1320,y,-.26)]
for i in range(-338,338):
 low=floodrow(4*i);high=floodrow(4*i+4)
 for k in range(7):face(grass if k in (4,6) else dirt,low[k],low[k+1],high[k+1],high[k])
put('Town on the far bank')
for j in range(400):
 X=R(904,1017);Y=R(-710,671)
 put('Crown5',shore(Y)+36+(X-904)*.36,Y,-10.29+(X-904)*.019,R(0,tau),R(1.,2.1))
