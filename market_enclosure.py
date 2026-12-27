section('03  ·  Chhatta Chowk')
start('Market | high sidewall and ventilation')
for sign in (-1,1):
 doorway(b,0,sign*8.1,8.6,4.375,3.546,1.34,1.18,1.09,.439,0,True)
 put_y=sign*8.116
 clerestory(0,put_y,8.624,1.339,1.18,0,5,c)
 for x in (-1.115,1.115):
  frame(c,x,sign*8.341,8.982,.74,2.403,.057,.137)
 frame(rose,0,sign*8.353,8.74,1.71,2.68,.077,.104)
 for i in range(7):
  box(b,(i-3)*.625,sign*8.247,11.85,.217,.58,.299)
 box(c,0,sign*8.235,12.103,4.374,.543,.079)
 box(b,0,sign*8.228,8.638,4.378,.443,.111)
for j in range(16):put('Market | high sidewall and ventilation',11+j*4.375+(9 if j>=8 else 0))
start('Market | east gable')
def market_gable():
 # The pointed central reveal is through-going at the end of the vaulted street.
 j=len(F)
 carved(b,7.77,1.12,7.88,3.61,12.9,False,1)
 for k in (-1,1):
  box(a,6.22*k,0,-.08,4.79,1.12,12.97)
  frame(c,6.14*k,-.605,8.978,3.833,3.58,.113,.146)
  frame(rose,6.14*k,-.687,9.16,3.36,3.108,.063,.177)
  frame(c,6.14*k,.615,8.978,3.833,3.58,.113,.146)
  for z in (4.35,8.41):
   box(c,6.16*k,0,z,4.78,1.48,.133)
  for x in [4.187,7.998]:
   for q in [0,8.6]:
    box(b,x*k,0,q,.38,1.431,4.30)
   for z in [.618,4.28,8.33,12.64]:
    box(c,x*k,0,z,.597,1.511,.112)
  for h in (1.07,5.92):
   for d in (-1,1):
    frame(rose,k*6.02,.618*d,h,3.41,2.971,.08,.135)
 box(c,0,0,12.86,17.5,1.39,.192)
 box(b,0,0,13.052,17.69,1.51,.226)
 for x in range(-10,11):batt(b,x*.809,0,13.278,.791,.674,.395)
 rot(j,87.656,0,D)
market_gable()
put('Market | east gable')
