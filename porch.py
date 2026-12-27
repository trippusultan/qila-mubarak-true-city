section('10  ·  Hammam')
start('Baths | west entrance loggia')
def vestibule():
 box(a,0,1.81,-.14,8.63,4.02,1.26)
 box(w,0,1.81,1.12,8.81,4.13,.17)
 stepcourt(0,-.24,1.29,5.56,7)
 for idx in [-1,0,1]:
  x=idx*2.61
  j=len(F)
  carved(w,2.2,.51,2.56,1.37 if idx else 1.74,4.76,False,7)
  rot(j,x,0,0,1.29)
  tileborder(x,1.91,1.306,2.14,2.85)
  for u in (-1,1):rosette(x+u*.839,-.285,5.283,.131,-1)
 for u in (-1,1):
  for i in [1,3]:
   x=u*1.305*i
   lat(w,x,0,1.29,[(.321,0),(.32,.13),(.279,.21),(.284,.33),(.191,.39),(.143,2.21),(.204,2.26),(.201,2.39),(.301,2.52),(.277,2.62)],16)
   box(w,x,0,3.84,.422,.526,2.23)
   for z in [1.48,1.62,3.67]:cyl(iv,x,0,z,.26,.043,16)
  doorway(w,3.93*u,1.93,1.29,3.81,4.77,2.42,2.55,1.51,.45,D,True)
  box(w,4*u,1.92,1.29,.41,3.57,.58)
 for z,h,t,m in [(6.03,.11,0,iv),(6.14,.19,.25,w),(6.33,.12,.63,w),(6.45,.097,.82,iv),(6.547,.23,.06,w)]:
  box(m,0,1.78,z,8.37+t,4.06+t,h)
 for i in range(12):batt(w,(i-5.5)*.692,-.145,6.772,.681,.77,.244)
 for u in (-1,1):
  for j in range(6):batt(w,u*4.064,.195+j*.65,6.772,.634,.77,.244,True)
vestibule()
put('Baths | west entrance loggia',473.84,129,0,-D)
section('25  ·  Shah Burj and waterworks')
start('Headworks | raised coping')
for s in [-1,1]:
 x=486+s*9.28

 for z0,dep,H in [(5.57,.36,.109),(5.68,.52,.104),(5.784,.65,.094)]:
  box(w,486+s*7.61,299.49,z0,9.41,dep,H)
put('Headworks | raised coping')
