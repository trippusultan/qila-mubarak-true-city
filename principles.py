# Local setting-out stations for the rebuilt precinct; registration happens once.
# Vertical datum = Lahori Gate threshold, all lengths in metres.
GRADE=-3.85
CREST=GRADE+.3048*75
BED=CREST-33.5
RIVER=-16.95
DITCH=BED+2.29
THICK=.3048*30
BEARING=.3048*45
RUN=CREST-2.1
def station(u):
 return u+35*max(0,min(1,(u-94)/48))
def xyz(t):return (station(t[0]),t[1],t[2])
def step01(t):return min(1,max(0,t))
def grade(x,y):
 # Western and southern approaches rise to bridge height near their bends
 if x<=-27 and abs(y)<367:
  return GRADE*step01((-x-27)/47)
 if y<-373:
  return GRADE*step01((-y-389)/48)
 return GRADE
def terrain(x,y):
 s=step01(max(-x-93,-y-452,y-542)/112)
 wave=.76*sin(.039*x+.03*y)+.53*cos(.063*y-.035*x)+.18*sin(.16*x+.081*y)
 return grade(x,y)+s*wave*step01((abs(y)-23)/13)
dust=mat('Alluvial silt','b39970',5,3.7,.84)
rose=mat('Rose quartzite','873e31',6,2.7,.69)
stonegrey=mat('Delhi quartzite','978274',6,1.72,.78)
pearl=mat('Carved chalk','f4ede1',2,1.26,.39)
teal=mat('Teal enamel','10595e',-1,1,.19,.17)
redcloth=mat('Kermes velvet','732127',-1,1,.82)
silvergold=mat('Parcel gilt','cc9a55',-1,1,.39,.81)
def mouldedWall(L,top,river):
 # Splayed lower revetment and narrower top walk.
 base=RIVER-2.4 if river else BED-.25
 levels=[(base,BEARING/2),(base+.56,BEARING/2),(top-5.33,THICK/2),(top,THICK/2)] if not river else [(base,4.1),(top,3.42)]
 for sign in (-1,1):
  for (z,r),(Z,R0) in zip(levels,levels[1:]):
   face(a,(-L/2,r*sign,z),(L/2,r*sign,z),(L/2,R0*sign,Z),(-L/2,R0*sign,Z))
  for k in [-1,1]:
   face(b,(k*L/2,0,base),(k*L/2,sign*levels[0][1],base),(k*L/2,sign*levels[-1][1],top),(k*L/2,0,top))
 topW=2*levels[-1][1]
 box(rd,0,0,top-.035,L,topW,.05)
 if river:return
 for z,d,dep,h,m in [(top-5.25,.065,.34,.19,b),(top-5.02,.079,.28,.08,c),(top-1.56,.05,.29,.19,b),(top-.83,.15,.26,.27,rose),(top-.55,.31,.42,.23,b),(top-.32,.4,.42,.11,c),(top-.21,.31,.4,.25,b)]:
  box(m,0,0,z,L,topW+2*d,h)
 box(b,0,THICK*.5-.18,top,L,.39,.82)
 box(c,0,THICK*.5-.18,top+.82,L,.48,.09)
# Hollow domes use an independent ceiling and curved shell.
def kupola(m,x,y,z,r,h,flutes=0,inside=True,detail=1):
 n=flutes*4 if flutes else (80 if detail==2 else 40)
 def course(profile,mt=0,fold=0):
  prev=None;first=len(F)
  for rad,e in profile:
   ring=[(x+r*rad*(1+fold*cos(flutes*tau*i/n))*cos(tau*i/n),y+r*rad*(1+fold*cos(flutes*tau*i/n))*sin(tau*i/n),z+h*e) for i in range(n)]
   if prev:
    for i in range(n):face(mt or m,prev[i-1],prev[i],ring[i],ring[i-1])
   prev=ring
  smooth[id(F)].append((first,len(F)))
 def cubic(pts,steps):
  out=[]
  for i in range(steps):
   t=i/steps;s=1-t
   out.append(tuple(a*s**3+3*b*t*s*s+3*c*s*t*t+d*t**3 for a,b,c,d in zip(*pts)))
  return out+[pts[-1]]
 count=15 if detail>1 else 8
 arc=cubic([(.805,.137),(1.27,.48),(.854,.715),(.38,.843)],count)
 arc+=cubic([(.38,.843),(.242,.88),(.113,.942),(.065,1)],count//2)[1:]
 course(arc,fold=.018 if flutes else 0)
 if inside:
  course([(.01,.801)]+[(.746*sin(u*pi/2/14),.118+.681*cos(u*pi/2/14)) for u in range(1,15)]+[(.746,-.005),(.81,-.005)])
 else:course([(0,.003),(.82,.003)])
 for rad,e,k,depth,mt in [(.81,0,.827,.06,m),(.827,.06,.902,.026,m),(.902,.086,.924,.022,iv if m==w else m),(.924,.108,.808,.035,m)]:
  lat(mt,x,y,z,[(rad*r,e*h),(k*r,(e+depth)*h)],n)
 for j in range(24 if detail==2 else 12):
  t=j*tau/(24 if detail==2 else 12);d=pi/(24 if detail==2 else 12)
  def leafp(q,rad,e):return x+rad*r*cos(t+q*d),y+rad*r*sin(t+q*d),z+h*e
  for sg in (-1,1):
   mt=silvergold if m in (w,cu) else c
   face(mt,leafp(0,.474,.814),leafp(sg,.261,.895),leafp(sg,.087,.998),leafp(0,.293,.911))
 lat(g,x,y,z+h*.946,[(.187*r,0),(.15*r,.045*h),(.083*r,.076*h),(.078*r,.106*h)],24,.079)
 fin(x,y,z+h*1.035,r*.52)
def parapet_back(m,span,h):
 for k in [-1,1]:box(m,0,k*span*.5,h,span,.23,.31)
