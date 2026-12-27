# Interpreted residential fit-out. All cutting and furniture take place on the shared
# mesh in its own coordinate frame. No changes to the per-instance scales or origins.
def complete_households():
 def reopen(name):
  global F,A,UVs
  F,A,UVs=units[name]
 def carve(x,y,z,dx,dy,dz,mt):
  # Remove the six faces belonging to a known axis-aligned box. Checking all
  # eight vertices makes an offset corner or different source mesh fail early.
  targets={(round(x+dx*i*.5,5),round(y+dy*j*.5,5),round(z+dz*k,5)) for i in (-1,1) for j in (-1,1) for k in (0,1)}
  for l,p in enumerate(F):
   if A[l]!=mt or abs(p[0][2]-z-dz)>.00001:continue
   if abs(sum(t[0] for t in p)-4*x)>.00001 or abs(sum(t[1] for t in p)-4*y)>.00001:continue
   if targets!={tuple(round(v,5) for v in t) for q in F[l:l+6] for t in q}:continue
   assert not smooth[id(F)]
   for arr in (F,A,UVs):del arr[l:l+6]
   return
  raise ValueError((x,y,z,dx,dy,dz))
 def jar(x,y,z,h,mt,steps=10):
  lat(mt,x,y,z,[(h*r,h*u) for r,u in [(.18,0),(.32,.18),(.337,.43),(.12,.76),(.119,.92),(.159,.95),(.155,1),(.119,1),(.108,.88)]],steps)
 def west(x,y,z):
  # Open threshold flanked by two true reveals with diagonal woodwork.
  doorway(iv,x,y,z,1.94,2.92,1.36,1.86,.716,.28,D)
  for s in (-1,1):
   Y=y+s*2.09
   for t in (-1,1):box(iv,x,Y+t*.84,z,.28,.57,2.92)
   box(iv,x,Y,z,.28,1.12,.89)
   box(iv,x,Y,z+2.36,.28,1.12,.56)
   for h in [.86,2.36]:box(b,x-.079,Y,z+h,.48,1.46,.09)
   clerestory(x,Y,z+.91,1.121,1.45,D,5,wood)
   box(iv,x,y+3.715*s,z,.28,1.01,2.92)
   box(b,x-.171,Y,z+2.462,.562,1.61,.095)
   for t in [-1,1]:
    rod(b,(x-.127,Y+t*.53,z+2.16),(x-.38,Y+t*.53,z+2.48),.042,n=4)
 def upper(idx,W,T,H):
  X=W*.5-2.58;Y=T*.5-4.61;Z=H+.26
  carve(X-1.91,Y,Z,.28,8.44,2.92,iv)
  for s in (-1,1):carve(X-2.06,Y+.01+s*2.09,H+1.15,.09,1.13,1.47,wood)
  # Open parapet where the stair terminates.
  carve(X-2.03,0,H+.25,.33,T-9.22,.31,c)
  box(c,X-2.03,-1.,H+.25,.33,T-11.22,.31)
  carve(0,Y,H+.25,W-9.22,.33,.31,c)
  box(c,-1.,Y,H+.25,W-11.22,.33,.31)
  west(X-1.91,Y,Z)
  box(rd,X-2.89,Y-.069,H+.14,1.97,1.869,.154)
  box(b,X-3.84,Y-.054,H+.227,.167,1.97,.73)
  box(c,X-3.84,Y-.054,H+.957,.226,2.04,.077)
  for i in range(25):
   u=T*.5-13+i*.34;ht=.02+(H+.27)*(i+1)/25
   box(rd,X-3.21,u-.01,ht,1.4,.362,.023)
   if i%2==0:
    rod(wood,(X-3.84,u,ht),(X-3.84,u,ht+.788),.034,n=6)
  rod(wood,(X-3.84,T*.5-13,.808+(H+.27)/25),(X-3.84,Y-.23,Z+.82),.051,n=8)
  # Ceiling joists with central brass pendant.
  for i in range(-5,6):
   box(wood,X,Y+i*.711,Z+2.755,3.64,.113,.168)
   for s in (-1,1):box(b,X+s*1.59,Y+i*.711,Z+2.641,.371,.178,.124)
  rod(cu,(X,Y,Z+2.137),(X,Y,Z+2.815),.011,n=6)
  lat(cu,X,Y,Z+1.965,[(.039,0),(.123,.065),(.192,.098),(.181,.145),(.078,.17)],16)
  # Lacquer storage, rolled quilts and inlaid serving trays.
  for s in (-1,1):
   y=Y+s*2.51
   box(wood,X+1.237,y,Z+.08,.795,1.512,.517)
   box(silk[3],X+1.237,y,Z+.593,.829,1.527,.083)
   for k in (-1,1):
    box(cu,X+1.237,y+.53*k,Z+.079,.837,.051,.612)
    for u in (-1,1):box(wood,X+1.237+.304*u,y+.594*k,Z,.099,.109,.137)
   for k in range(3):
    yy=y+(k-1)*.414
    rod(silk[(idx+k+s)%9],(X+.91,yy,Z+.808),(X+1.582,yy,Z+.808),.132,n=12)
    for h in [.97,1.51]:rod(silk[4],(X+h,yy,Z+.808),(X+h+.027,yy,Z+.808),.137,n=12)
   box(wood,X-1.163,y,Z+.061,.75,1.168,.262)
   cyl(cu,X-1.163,y,Z+.323,.311,.034,16)
   jar(X-1.163,y,Z+.357,.436,teal,14)
   for k in (-1,1):lat(g,X-1.19,y+k*.212,Z+.357,[(.046,0),(.079,.101),(.067,.101),(.04,.018)],10)
  box(car,X+1.113,Y,Z+.049,1.096,2.91,.046)
  for s in (-1,1):
   oval(silk[(3+idx)%9],X+1.11,Y+s*.766,Z+.168,.388,.413,.106,12)
  rod(silk[3],(X+1.49,Y-1.36,Z+.277),(X+1.49,Y+1.36,Z+.277),.192,n=16)
  for i in [-1.27,-1.16,1.16,1.27]:rod(g,(X+1.49,Y+i,Z+.277),(X+1.49,Y+i+.025,Z+.277),.199,n=16)
  for s in [-1,1]:
   box(b,X+s*1.86,Y,Z+3.191,.29,8.32,.352)
   box(c,X+s*1.86,Y,Z+3.541,.388,8.43,.087)
   box(b,X,Y+s*4.04,Z+3.191,3.72,.23,.352)
   box(c,X,Y+s*4.04,Z+3.541,3.77,.319,.087)
 for idx,(width,depth,height) in enumerate([(32.,30.,4.26),(54.,34.,4.77),(24.,24.,3.8),(65.,37.,5.21)]):
  reopen('Domestic court '+str(idx))
  if idx!=2:upper(idx,width,depth,height)
  box(rd,0,0,-.027,width-.37,depth-.37,.029)
  for side in range(4):
   W,T=(width,depth) if side%2==0 else (depth,width)
   n=round((W-9.22)/4.51);mod=(W-9.22)/n
   for i in range(n):
    x=(i-(n-1)*.5)*mod
    if not side and abs(x)<=3.2:continue
    j=len(F)
    # Low storage chests, folded cloth and sleeping platform in each bay.
    box(wood,-1.1,1.03,.682,1.491,.692,.062)
    for k in (-1,1):
     box(cu,-1.1+.51*k,1.03,.091,.037,.674,.658)
     box(wood,1+.369*k,1.127,.03,.105,1.41,.61)
    if (i+side+idx)%3==0:
     jar(-1.219,.988,.744,.481,teal,8)
     cyl(cu,-.73,1.09,.744,.122,.094,8)
    else:
     for k in range(3):box(silk[(idx+side+i+k)%9],-1.09,1.04,.744+.083*k,1.112-k*.11,.59,.079)
    rod(silk[(i+side)%9],(.642,.641,.657),(1.358,.641,.657),.117,n=8)
    for k in [-1,1]:
     box(wood,k*.553,.339,.044,.061,.094,2.19)
     box(b,k*.656,.448,.037,.165,.346,2.63)
     box(wood,0,.471,1.28+.89*k,1.21,.34,.079)
    box(b,0,.457,2.624,1.59,.467,.131)
    box(silk[4],-.63,3.22,.043,1.67,.041,.006)
    box(wood,0,2.27,height-.197,mod,.125,.197)
    rot(j,x,-T*.5)
    rot(j,r=side*D)
 # Street courtyards share simple low furniture. Leave the axial opening clear.
 for i in range(6):
  reopen('Haveli '+str(i))
  box(rd,0,0,-.556,8.32,7.63,.64)
  for k in (-1,1):
   for s in (-1,1):
    y=4.92 if s==1 else -5.41
    box(car,k*2.34,y,.122,2.022,2.28,.026)
    box(wood,k*3.388,y,.12,.67,2.46,.311)
    box(silk[(i+s+k)%9],k*3.388,y,.431,.65,2.39,.129)
    box(car,k*6.94,s*3.44,.127,1.124,3.144,.019)
    box(wood,k*5.02,s*3.44,.127,.884,2.05,.347)
    box(silk[(i+s)%9],k*5.02,s*3.44,.474,.84,1.99,.123)
 # Cut a headwell above each ladder, preserving the front gallery rail.
 reopen('Bazaar bay')
 for k in [-1,1]:
  carve(0,k*6,4.54,4.38,4,.22,iv)
  for x,y,dx,dy in [(-1.945,6,.49,4),(.685,6,3.01,4),(-1.26,4.89,.88,1.78),(-1.26,7.45,.88,1.1)]:
   box(iv,x,k*y,4.54,dx,dy,.22)
  for sx in (-1,1):
   rod(wood,(-1.26+sx*.308,k*5.92,.413),(-1.26+sx*.308,k*6.81,4.74),.041,n=6)
  for i in range(13):
   y=k*(5.92+.89*(i+1)/14);z=.413+4.327*(i+1)/14
   rod(wood,(-1.575,y,z),(-.945,y,z),.031,n=6)
 for name in ['Bazaar bay']+['Domestic court '+str(i) for i in range(4)]+['Haveli '+str(i) for i in range(6)]:
  ff,aa,uv=units[name]
  assert len(ff)==len(aa)==len(uv) and all(mt in mats for mt in aa)
complete_households()
