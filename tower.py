def gatehouse():
 # Two octagons with three levels and open arches toward the passage.
 for sign in [-1,1]:
  X=sign*15.57
  cyl(a,X,0,BED-.2,10.11,.2-BED,8)
  for floor,(z,Z) in enumerate([(0,7.76),(7.76,15.21),(15.21,22.23)]):
   H=Z-z
   if floor==0:cyl(rd,X,0,z-.032,10.35,.054,8)
   for t in range(8):
    mark=len(F);outside=t in (0,1,7)
    front=t==0
    side=(t==(6 if sign==1 else 2))
    span=6.67
    for k in (-1,1):
     box(b,k*3.65,-9.185,z,.78,.84,H)
     box(rose,k*3.66,-9.661,z+.36,.26,.162,H-.65)
     box(c,k*3.64,-9.692,z+.42,.091,.183,H-.8)
    arch(b,0,-9.174,z,span,H-3.71,3.18,H,.72,0,c)
    # The inward door at ground level, a window on the upper landing.
    if side or t==4:
     arch(a,0,-8.85,z,2.5,2.77,1.42,H-.25,.41,0,c)
     for sg in [-1,1]:box(a,sg*2.31,-8.85,z,2.16,.42,H-.85)
    elif floor==0:
     box(a,0,-8.8,z,6.8,.47,H-.19)
     frame(b,0,-9.099,z+.44,5.99,H-1.41,.136,.12)
     for u in (-1.49,1.49):frame(rose,u,-9.136,z+.74,2.63,3.09,.13,.083)
    else:
     for sg in [-1,1]:box(a,sg*2.37,-8.833,z,2.2,.485,H-.53)
     box(a,0,-8.84,z,2.66,.54,1.32)
     arch(a,0,-8.836,z,2.59,3.44,1.51,H-.28,.5,0,b)
     for u in range(11):cyl(b,(u-5)*.229,-8.91,z+1.31,.048,.61,8)
     box(c,0,-8.93,z+1.92,2.72,.22,.095)
    for q in [-1,1]:
     lat(c,q*3.29,-9.59,z,[(.187,0),(.216,.29),(.149,.38),(.115,H-4.02),(.219,H-3.84),(.205,H-3.69)],10)
    if t not in (4,6,2):
     box(b,0,-9.54,z+.11,7.72,.5,.27)
    if floor==2:
     for u in [-2.87,-.96,.96,2.87]:batt(b,u,-9.367,Z+.41,1.85,1.78,.65)
    rot(mark,X,0,t*pi/4)
   # A lightwell cut into the upper floor slabs with a central winding stair.
   for k in range(8):
    def octpt(i,rad,ht):return (X+rad*cos((i+.5)*pi/4),rad*sin((i+.5)*pi/4),ht)
    A1,A2=[octpt(i,10.52,Z) for i in (k,k+1)];B1,B2=[octpt(i,2.23,Z) for i in (k,k+1)]
    # The roof beneath the kiosk retains the stair opening.
    for level in (Z-.24,Z):
     pts=[octpt(i,r,level) for i,r in [(k,10.52),(k+1,10.52),(k+1,2.23),(k,2.23)]]
     face(rd,*pts)
    for radius in (2.23,10.52):
     face(b,octpt(k,radius,Z-.24),octpt(k+1,radius,Z-.24),octpt(k+1,radius,Z),octpt(k,radius,Z))
   for u in range(40):
    h0=z+H*(u+1)/40;theta=2*pi*u/40
    p=len(F);box(rd,1.215,0,h0-H/40,2.11,.365,H/40)
    rot(p,X,0,theta)
   for dz,rad,l in [(-.35,10.59,.15),(-.19,10.72,.12),(-.07,10.55,.107)]:
    lat(b,X,0,Z+dz,[(rad-.8,0),(rad,0),(rad,l),(rad-.8,l)],8)
  cyl(a,X,0,0,.354,22.71,16)
  kiosk(b,X,0,22.41,4.39)
  for u in [4.12,5.33]:
   box(b,sign*u,-7.72,0,.56,1,22.52)
   frame(c,sign*u,-8.26,.63,.48,13.15,.058,.095)
  box(b,5.04*sign,-6.74,0,2.75,2.55,22.31)
  box(b,5.04*sign,6.74,0,2.75,2.55,22.31)
  for s in (-1,1):
   for k in (-1,1):
    box(c,sign*4.07,k*5.37,0,.63,.55,8.35)
   arch(b,5.1*sign,0,0,10.41,6.43,4.31,13.89,2.93,0,c,True)
   break
  for k in (-1,1):
   box(a,5.09*sign,k*4.09,0,2.75,2.13,13.66)
  for base in (0,7.76,15.21):
   box(rd,5.36*sign,0,base-.202,3.86,6.1,.24)
  lat(w,sign*6.45,-8.037,21.31,[(.39,0),(.51,.51),(.37,1.23),(.251,5.02),(.456,5.13),(.364,5.46)],12)
  kiosk(w,sign*6.45,-8.037,26.7,.655)
 # Outer gate arch and roof vault.
 arch(a,0,0,0,7.3152,8.0468,4.45,14.16,15.92,0,b)
 for k in (-1,1):
  arch(b,0,k*8.07,0,7.3152,8.0468,4.45,22.51,.48,0,c)
  for m0,z0,h0 in [(c,14.19,.23),(b,14.48,.38),(b,20.93,.19),(c,21.19,.126),(b,22.33,.42)]:
   box(m0,0,8.26*k,z0,12.71,1.12,h0)
  frame(c,0,k*8.31,15.31,10.29,4.8,.17,.184)
  frame(rose,0,k*8.32,15.65,9.68,4.14,.18,.149)
  for sg in [-1,1]:rosette(sg*2.877,8.373*k,11.91,.36,k)
 for z in [14.16,22.38]:box(rd,0,0,z,13.1,16,.32)
 for i in range(-3,4):
  x=i*1.654
  arch(b,x,-7.56,22.63,1.419,1.24,.78,2.34,.6,7,c)
  for k in (-1,1):box(b,x+k*.774,-7.56,22.64,.22,.65,2.32)
  kupola(w,x,-7.56,24.99,.753,.82,0,False)
 box(b,0,-7.56,24.89,11.98,1.41,.144)
 for sign in (-1,1):
  # Timber doors held open against the walls.
  X=sign*3.52
  box(wood,X,-3.18,.036,.21,3.82,7.97)
  for i in range(12):box(wood,X-sign*.113,-4.92+.318*i,.11,.054,.298,7.78)
  for h in range(10):
   z=.44+h*.791
   box(cu,X-sign*.149,-3.18,z,.068,3.81,.073)
   for i in range(8):oval(g,X-.204*sign,-4.89+.485*i,z+.03,.065,.072,.072,7)
  for y in (-7.51,4.37,7.42):
   for z0,u0,d0 in [(0,.427,.45),(.45,.36,.16),(.61,.201,7.02),(7.63,.29,.21),(7.84,.35,.23)]:
    box(b,sign*3.63,y,z0,u0,.63,d0)
   if sign==1:
    pts=path(7.16,4.42)
    for (u,v),(U,V) in zip(pts,pts[1:]):
     for offset in (-.177,.177):
      rod(c,(u,y+offset,8.006+v),(U,y+offset,8.006+V),.098,n=8)
     face(b,(u,y-.2,8.006+v),(U,y-.2,8.006+V),(U,y+.2,8.006+V),(u,y+.2,8.006+v))
 box(rd,0,0,-.17,8.14,18,.206)
 box(b,0,8.34,12.105,9.5,.81,3)
 for sg in (-1,1):box(b,4.196*sg,8.33,0,1.21,1.04,12.22)
