# The original inventories do not establish the actual mirror tessellation,
# hangings, textiles or loose furnishings. These are material interpretations.
def palace_interiors():
 mirror=mat('Backed mirror glass','e3e8e5',-1,1,.058,.966)
 warm=mat('Silvered glass | warm','ede1c7',-1,1,.113,.929)
 niche=mat('Niche | painted lime','dbbc88',6,1.21,.54)
 section('07  ·  Rang Mahal')
 # A bevelled rosette fitted to the surviving diamond module in the end rooms.
 # Local normal points down -Y. Slightly canted facets reflect different
 # parts of the room, even in an otherwise completely flat wall.
 def jewel(x,z,R,index):
  def pt(t,q,d):
   return x+R*q*cos(t),-d,z+R*q*1.179*sin(t)
  for i in range(8):
   t=i*pi/4;u=t+pi/8;v=t+pi/4
   d=.037+.005*cos(5*t+index)
   mt=mirror if (i+index)%4 else warm
   p=[pt(t,.237,.028),pt(u,.707,d),pt(t,.97,.023),pt(t-pi/8,.707,d)]
   q=[pt(t,.187,.025),pt(u,.719,.024),pt(t,1.061,.021),pt(t-pi/8,.719,.024)]
   # Split the kite along its spine, then chase the perimeter in gold.
   face(mt,p[0],p[1],p[2]);face(mt,p[0],p[2],p[3])
   for h in range(4):face(g,q[h-1],p[h-1],p[h],q[h])
   face(ja if index%2 else la,pt(t,.2,.029),pt(v,.2,.029),(x,-.049,z))
 start('Rang | mirrored flower field')
 box(niche,0,.019,-.309,5.976,.036,3.507)
 for i in range(10):
  x=(i-4.5)*.59
  for j in range(5):
   z=j*.71
   jewel(x,z,.179,i+j)
   if i!=9 and j!=4:
    xx=x+.295
    for k in range(4):
     def diamond(l,r):
      t=l*D
      return xx+.192*r*cos(t),-.024+.004*r,z+.355+.218*r*sin(t)
     face(g,diamond(k,1),diamond(k+1,1),diamond(k+1,.887),diamond(k,.887))
     face(warm if (i+j+k)%3 else mirror,diamond(k,.887),diamond(k+1,.887),(xx,-.037,z+.355))
 for h in [-.428,3.185]:
  box(ja,0,-.008,h,5.89,.031,.089)
  for dz in [-.024,.082]:box(g,0,-.023,h+dz,5.91,.037,.014)
  for i in range(25):
   x=(i-12)*.231
   face(warm,(x-.071,-.026,h+.04),(x,-.026,h+.076),(x+.071,-.026,h+.04),(x,-.026,h+.006))
 # A hand-sized mirror mosaic in the soffit, repeated by instancing.
 start('Rang | mirrored soffit')
 for i in range(-4,5):
  for j in range(-3,5):
   x=i*.533;y=(j-.5)*.551
   if abs(x)<.67 and abs(y)<.67:continue
   for k in range(8):
    def p(u,r,d):return x+.234*r*cos(u*pi/4),y+.234*r*sin(u*pi/4),d
    core=p(k,0,-.034);mid=p(k+.5,.64,-.011);tip=p(k,1,0)
    face(mirror if k%2 else warm,core,p(k,.169,-.026),tip,mid)
    face(si,core,mid,p(k+1,.977,0))
   for k in range(4):
    face(g,p(k*2,.079,-.041),p(k*2+2,.079,-.041),p(0,0,-.052))
 start('Rang | slivered window lattice')
 clerestory(0,0,0,1.305,1.184,0,8,w)
 for z in (0,1.152):box(iv,0,0,z,1.442,.146,.065)
 for s in [-1,1]:
  for u in [-1,1]:
   x=488+5.47*u;y=19.27*s
   for side in [-1,1]:
    put('Rang | mirrored flower field',x,y+side*2.876,2.52,0 if side>0 else pi)
   put('Rang | mirrored soffit',x,y,6.895)
   put('Rang | slivered window lattice',488+8.93*u,y,2.336,D)
 # A tray with turned feet, raised rim, fluted flask and two cups.
 start('Palace | chased ewer and drinking cups')
 for s in (-1,1):
  for v in (-1,1):
   lat(wood,s*.313,v*.183,0,[(.042,0),(.038,.038),(.025,.089),(.047,.122),(.031,.151),(.049,.22)],10)
 for z,t,H,mt in [(.22,0,.071,wood),(.291,.014,.021,g),(.312,-.009,.037,wood)]:
  box(mt,0,0,z,.784+t,.498+t,H)
 lat(cu,0,0,.349,[(0,0),(.214,0),(.232,.027),(.232,.04),(.222,.04),(.195,.019),(0,.019)],24)
 lat(silvergold,-.098,0,.368,[(.077,0),(.079,.031),(.042,.073),(.119,.126),(.117,.21),(.057,.267),(.039,.376),(.058,.433),(.043,.461),(.008,.511)],20,.043)
 for j in range(14):
  def link(k):
   t=k*pi/14
   return -.133-.107*sin(t),0,.642+.092*cos(t)
  rod(g,link(j),link(j+1),.009,n=5)
 for j in range(8):
  def spout(k):
   v=k/8
   return -.048+.182*v,0,.531+.24*v**1.68
  rod(silvergold,spout(j),spout(j+1),.036-.003*j,.033-.003*j,n=8)
 for v in [-1,1]:
  lat(teal,.101,.088*v,.368,[(.041,0),(.037,.017),(.052,.065),(.052,.108),(.044,.108),(.042,.067),(.026,.017),(0,.017)],12)
  lat(g,.101,.088*v,.468,[(.053,0),(.054,.009),(.043,.009)],12)
 for s in (-1,1):
  for u in (-1,1):put('Palace | chased ewer and drinking cups',488+u*6.07,19.08*s,1.151,0 if s>0 else pi)
 section('09  ·  Mumtaz Mahal')
 start('Mumtaz | frieze and lamp niche')
 # Two levels of inset limestone fields and an arched surround.
 box(iv,0,0,0,.768,.099,2.464)
 for x in (-.333,.333):
  box(pearl,x,-.081,0,.067,.099,2.36)
  for z in (.049,1.257,2.305):box(iv,x,-.098,z,.102,.133,.063)
 frame(ja,0,-.063,.078,.537,1.061,.018,.056)
 frame(w,0,-.081,.124,.454,.973,.036,.053)
 for j in range(6):
  t=j*pi/3
  leafstone(0,-.11,.707,.153*cos(t),.214*sin(t),.039,ja if j%2 else ruby,.011)
 box(niche,0,-.068,1.246,.608,.049,1.078)
 arch(pearl,0,-.119,1.269,.586,.604,.345,1.092,.099,5,iv)
 box(w,0,-.155,1.231,.802,.334,.068)
 lat(cu,0,-.223,1.3,[(.031,0),(.038,.042),(.022,.097),(.093,.127),(.112,.186),(.09,.18),(.067,.144)],12)
 start('Mumtaz | sunken ceiling rosette')
 for j in range(3):
  r=1.411-.028*j
  lat([iv,w,g][j],0,0,0,[(r,0),(r,-.047),(r-.028,-.057)],24)
 for j in range(12):
  t=j*tau/12
  def petal(a0,R,h):return R*cos(t+a0),R*sin(t+a0),h
  for k in [-1,1]:
   face(niche if j%2 else iv,petal(0,.24,-.079),petal(k*.198,.829,-.052),petal(0,1.245,-.048),petal(0,.716,-.142))
   rod(g,petal(0,.24,-.081),petal(k*.198,.829,-.055),.011,n=4)
   rod(g,petal(k*.198,.829,-.055),petal(0,1.245,-.051),.011,n=4)
 lat(cu,0,0,-.16,[(.04,0),(.168,.028),(.241,.073),(.268,.152)],16)
 start('Mumtaz | cotton-lined coffer')
 for z,H,L,T,mt in [(0,.094,1.05,.52,wood),(.094,.417,.978,.481,wood),(.511,.029,1.02,.507,cu),(.54,.064,1.041,.517,wood)]:
  box(mt,0,0,z,L,T,H)
 for k in (-1,1):
  box(cu,k*.352,0,.059,.046,.524,.551)
  for j in range(5):oval(g,k*.352,-.265,.113+j*.105,.014,.009,.014,6)
 for j in range(3):
  box(silk[3+j],0,0,.605+.054*j,.874-.083*j,.439,.052)
  for k in (-1,1):box(g,k*(.385-.0415*j),-.222,.607+.054*j,.014,.011,.047)
 start('Mumtaz | inset marble field')
 tileborder(0,0,0,3.165,3.591)
 for u in [-1,1]:
  for v in [-1,1]:star_tile(u*.993,v*1.205,.012,.236,ruby,ja)
 for i in range(-2,3):
  x=488+3.922*i
  for j in range(-2,3):
   y=-149+4.262*j
   put('Mumtaz | sunken ceiling rosette',x,y,7.008)
   if i and j:put('Mumtaz | inset marble field',x,y,1.151)
  for s in (-1,1):
   # Offset each niche into the bay, away from the main door jambs.
   for k in (-1,1):
    put('Mumtaz | frieze and lamp niche',488+4.06*i+k*1.31,-149+s*10.667,1.23,0 if s>0 else pi)
   if abs(i)==1:
    put('Mumtaz | cotton-lined coffer',x+.873*i,-149+9.927*s,1.151,0 if s>0 else pi)
    put('Palace | chased ewer and drinking cups',x-1.078*i,-149+9.778*s,1.151,0 if s>0 else pi)
    put('Floor cushions',x,-149+s*4.261,1.156,0 if s>0 else pi,.888)
   if abs(i)==2:
    for k in (-1,1):put('Palace | chased ewer and drinking cups',x,-149+k*(5.54 if s>0 else 9.93),1.151)
 section('08  ·  Khas Mahal')
 for u in (-1,1):
  for k in (-1,1):
   put('Palace | chased ewer and drinking cups',488+u*4.16,43+k*4.65,1.151,D)
   put('Mumtaz | cotton-lined coffer',488+u*7.356,43+k*9.951,1.155,D)
palace_interiors()
