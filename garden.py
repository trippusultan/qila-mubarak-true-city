section('12  ·  Hayat Bakhsh Bagh')
hall('Sawan',373,289,3,3,15,11,5.23,w,.77)
hall('Bhadon',373,158,3,3,15,11,5.23,w,.77)
# reorient rain pavilions to face each other
for i,(gr,n,x,y,z,r,s,m) in enumerate(places):
 if gr not in ('Sawan','Bhadon'):continue
 Y=289 if gr=='Sawan' else 158;sgn=1 if Y==289 else -1
 places[i]=gr,n,373-sgn*(y-Y),Y+sgn*(x-373),z,r+sgn*D,s,m
section('12  ·  Hayat Bakhsh Bagh')
start('Garden beds')
for x,y,L,T in [(373,223.5,136,130),(251,223.5,102,130),(400,0,65,67),(411,83,54,48)]:
 box(grass,x,y,-.08,L,T,.11)
 for k in [-1,1]:
  box(rd,x+k*L/2,y,-.08,3,T+3,.19);box(rd,x,y+k*T/2,-.08,L,3,.19)
 for e in [0,1]:
  j=len(F);W=T if e else L
  box(ma,0,0,0,W,10,.17);box(water,0,0,.18,W,3.4,.07)
  for k in [-1,1]:box(w,0,k*1.81,.17,W,.31,.25)
  rot(j,x,y,e*D,e*.01)
 box(ma,x,y,.27,16,16,.17);box(water,x,y,.45,14,14,.051)
 for k in [-1,1]:
  box(w,x+7*k,y,.42,.43,14.36,.27);box(w,x,y+7*k,.42,14.36,.43,.27)
 cyl(g,x,y,.51,.31,.62);cyl(w,x,y,1.11,.96,.17,16)
 for j in range(12):
  a0=tau*j/12
  def jet(t):return x+cos(a0)*t*2.37,y+sin(a0)*t*2.37,1.31+5*t-5.91*t*t
  for i in range(12):rod(water,jet(i/12),jet((i+1)/12),.031,.026,4)
for x,y,L,T in [(283,0,125,148),(128,0,72,125),(415,43,52,12),(412,129,69,37)]:
 box(rd,x,y,-.081,L,T,.083)
put('Garden beds')
start('Service court')
for k in [-1,1]:
 box(iv,0,k*13,-.1,32,5,4.21);box(b,0,k*13,4.11,32.4,6,.41)
 box(a,k*13,0,-.1,5,23,4.2);box(b,k*13,0,4.13,6,22,.41)
 for i in range(6):box(wood,i*4-10,k*10.4,0,1.62,.25,2.56)
box(rd,0,0,-.08,22,22,.14)
for x,y,n,q in [(30,-271,3,7),(32,48,3,8),(211,-303,5,6),(390,-301,2,4),(221,111,5,1),(224,316,4,2),(120,342,2,4),(369,-102,2,1)]:
 for i in range(n):
  for j in range(q):
   if random.random()>.16:put('Service court',x+i*38,y+j*36,0,0,R(.76,1.08))
section('13  ·  Orchard and cypress')
def branchcloud(x,y,z,r,cy=False,simple=False):
 mt=pick(leaf[:5])
 for i in range(12 if simple else 170):
  u=R(0,tau);v=R(-1,1);t=(1-v*v)**.5;rr=r*R(.44,1)
  X=x+rr*t*cos(u);Y=y+rr*t*sin(u);Z=z+rr*v*(1.26 if cy else .77)
  size=r*(.53 if simple else .146)
  for k in range(2 if simple else 3):
   aa=u+k*2.09;h=size*R(-1.2,1.2);L=size*R(.6,1.15)
   dx=L*cos(aa);dy=L*sin(aa)
   m=mt if k==0 else pick(leaf[:5])
   if not simple and cy:
    # Thin flattened sprays ascend along the cypress rather than pointing down.
    sc=.63+.19*sin(30*Z)
    d=(dx*.53,dy*.53,abs(h)*.59+.09)
    face(m,(X-d[0],Y-d[1],Z-d[2]),(X-dy*sc*.59,Y+dx*sc*.59,Z+L*.18),(X+d[0],Y+d[1],Z+d[2]),(X+dy*sc*.59,Y-dx*sc*.59,Z-L*.11))
   elif not simple:
    # Curled, tapering leaf clusters, split along the midrib.
    for side in (-1,1):
     face(m,(X-dx*.83,Y-dy*.83,Z-h*.74),(X-dy*.45*side,Y+dx*.45*side,Z+L*.04),(X+dx*.89,Y+dy*.89,Z+h*.74),(X,Y,Z+L*.26))
   else:face(m,(X-dx,Y-dy,Z-h),(X-dy*.67,Y+dx*.67,Z+L*.39),(X+dx,Y+dy,Z+h),(X+dy*.56,Y-dx*.56,Z-L*.17))
for i in range(7):
 start('Crown'+str(i));cy=i in [4,6];simple=i>=5
 rod(wood,(0,0,0),(.13,0,4.55),.127 if cy else .23,.05 if cy else .083,8)
 if cy:
  rod(wood,(.13,0,4.5),(.08,0,8.06),.054,.013,8)
  for j in range(10):
   if not simple:
    for k in range(6):
     th=k*pi/3+j*2.4;u=.84*(1-j*.09)
     rod(wood,(.09,0,1.24+.715*j),(.09+u*cos(th),u*sin(th),1.83+j*.72),.03,.007,5)
   branchcloud(.08,0,1.62+j*.72,1.29*(1-j*.085),True,simple)
 else:
  for j in range(12):
   aa=j*2.4;t=R(1.63,3.58)*(1-j*.042);x=t*cos(aa);y=t*sin(aa);z=3.76+j*.31+R(-.57,.58)
   p=(x*.56,y*.56,z-1.2)
   rod(wood,(.09,0,1.53+j*.24),p,.11,.061);rod(wood,p,(x,y,z),.065,.023)
   branchcloud(x,y,z,R(1.5,2.1),False,simple)
def tree(x,y,cy=False,s=1):
 put('Crown'+str(4 if cy else random.randrange(4)),x,y,0,R(0,tau),s*R(.81,1.27),4)
for x,y,L,T in [(373,223.5,136,130),(251,223.5,102,130),(400,0,65,67),(411,83,54,48)]:
 for k in [-1,1]:
  for v in [-1,1]:
   for i in range(11,int(L/2-2),7):tree(x+i*k,y+7.11*v,True,.86)
   for i in range(13,int(T/2-2),7):tree(x+7.15*k,y+v*i,True,.82)
   for i in range(16,int(L/2-2),9):
    for j in range(16,int(T/2-2),10):tree(x+k*i+R(-2,2),y+v*j+R(-1,1),False,.88 if (x!=411 or v>0 or k<0) else .19)
for k in [-1,1]:
 for i in range(11):tree(233+i*9,k*64,False,1.22)
 for i in range(54):tree(-84-i*11,k*5.3,False,1.16)
for i in range(245):
 x=R(17,446);y=R(-334,337)
 if (y<-90 or y>289 or (x<140 and abs(y)>18)) and (30<x<375 or abs(y)<258):tree(x,y,False,1.56)
for i in range(145):tree(R(-94,-66),pick([-1,1])*R(40,298),False,R(.7,1.83))
for i in range(310):tree(R(1000,1100),R(-687,835),False,2)
start('Flower border')
for j in range(84):
 x=R(-1.5,1.5);y=R(-.4,.4);z=R(.12,.59);m=pick(leaf)
 face(m,(x-.08,y,.02),(x+.08,y,.02),(x+R(-.18,.18),y+.08,z))
 if j%3==0:face(pick([silk[0],silk[1],w,ruby]),(x-.06,y,z),(x,y-.051,z+.073),(x+.06,y,z),(x,y+.06,z+.051))
for k in [-1,1]:
 for j in [-1,1]:
  line('Flower border',(373+k*9,218+j*5.37),(373+k*60,218+j*5.37),3)
  line('Flower border',(373+k*5.37,218+j*9),(373+k*5.37,218+j*49),3,0,0,1)
section('14  ·  People')
exec(compile(open('portrait.py',encoding='utf8').read(),'portrait.py','exec'))
for i in range(10):
 start('Attendant'+str(i))
 cloth=silk[i];sash=pick([silk[1],silk[3],silk[4],silk[2]]);tur=pick([silk[6],silk[0],silk[1],silk[3]])
 for k in [-1,1]:
  x=k*.103
  rod(iv,(x,0,.75),(x,.02,.09),.094,.056,8);oval(wood,x,-.047,.058,.069,.137,.058,8)
  raised=(i%3==0 or (k==1 and i%2))
  elbow=(k*.244,.012,1.069) if raised else (k*.253,.036,1.061)
  wrist=(k*.102,-.205,1.112) if raised else (k*.194,-.091,.872)
  hand=(k*.065,-.216,1.126) if raised else (k*.187,-.106,.819)
  mark=len(F)
  oval(cloth,k*.164,0,1.312,.089,.098,.074,12)
  rod(cloth,(k*.164,0,1.313),elbow,.089,.067,12)
  oval(cloth,*elbow,.071,.068,.069,8)
  rod(cloth,elbow,wrist,.071,.046,12)
  cuff=tuple(.89*d+.11*e for d,e in zip(wrist,elbow))
  rod(sash,cuff,wrist,.054,.051,12)
  oval(skin,*hand,.044,.046,.07 if not raised else .037,8)
  for j in range(4):
   oval(skin,hand[0]+(j-1.5)*.014,hand[1]-.021,hand[2]-.027,.008,.012,.039,5)
  smooth[id(F)].append((mark,len(F)))
 garment(i,cloth,sash)
 box(sash,.113,-.145,.611,.074,.046,.464)
 rod(g,(-.124,-.082,1.38),(.148,-.1,1.234),.009)
 for l in range(7):
  oval(g,.125,-.116,1.21-.016*l,.008,.008,.008,5)
 for j in range(12):
  t=j/11
  rod(sash,(-.132+.271*t,-.14,-.034*sin(t*pi)+1.048),(-.132+.271*(t+.09),-.14,-.034*sin((t+.09)*pi)+1.048),.021,n=6)
 portrait(i,tur)
for x0,y0,z,N,L,T in [(275,0,.017,110,93,96),(123,0,.01,43,51,44),(342,0,1.27,24,11,49),(449,83,1.18,7,4,18),(373,218,.19,16,88,9),(-40,15,.07,13,4,20),(-115,11,.02,38,66,6),(167,-178,.05,44,17,232),(400,0,.15,14,44,10)]:
 for i in range(N):
  x=x0+R(-L/2,L/2);y=y0+R(-T/2,T/2)
  if x0 in (373,400):
   if abs(x-x0)<10:continue
   y=y0+pick([-1,1])*3.43
  if x0==342 and (x<339 or y<-6 or abs(y)<5 or min(abs(x-k) for k in (340.68,347.32))<.71):continue
  if x0==449:
   if y<86:continue
   x=450.56+(y-86)*.14
  name='Attendant'+str(random.randrange(10));ang=R(0,tau);sz=R(.91,1.09)
  if x0==-40:x=-23;y=44+i*1.27
  if x0 in (275,342) and abs(y)<8 and x<316 and x>294:continue
  if x0==123 and i%2==0:y=R(7,15)
  put(name,x,y,z,ang,sz,1 if i%5 or x0 in (342,449,373,400,-40) else 2)
for i in range(16):
 for k in [-1,1]:
  x=11+i*4.375+(9 if i>=8 else 0)
  put('Attendant'+str(i%10),x,k*6.26,.41,pi if k<0 else 0,1,1)
  if i%2:
   m='Attendant'+str(random.randrange(10));yy=k*R(2,3.23);rr=R(0,tau)
   if x>28 or k<0 and x<14:put(m,x,yy,.04,rr,1,1)
section('15  ·  Flocks')
start('Kite')
oval(dk,0,0,0,.26,.078,.067,8)
for k in [-1,1]:
 face(dk,(.08,0,0),(.13,k*.41,.11),(-.124,k*.46,.1),(-.17,0,0))
 face(dk,(.13,k*.41,.11),(-.083,k*.84,.13),(-.19,k*.76,.11),(-.124,k*.46,.1))
face(dk,(-.1,-.05,0),(-.1,.05,0),(-.43,.13,.01),(-.43,-.13,.01))
for x,y,z in [(0,0,34),(373,235,17),(421,129,15),(298,65,19),(482,47,19)]:
 for j in range(18):put('Kite',x+R(-25,25),y+R(-25,25),z+R(-4,11),R(-1,1),R(.62,1.28),3)
