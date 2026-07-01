from math import sin
from random import random
from tensor import Tensor
from optimizer import SGD
from lr_scheduler import StepLR,ExponentialLR,CosineLR


a=Tensor(random())
b=Tensor(random())
c=Tensor(random())
params=[a,b,c]
BATCH_SIZE=32
EPOCHS=400000
LR=0.5
optimizer=SGD(params,LR)
#scheduler=CosineLR(optimizer,0.5,0.0001,0.001)
#scheduler=ExponentialLR(optimizer,0.99999)
scheduler=StepLR(optimizer,1000,0.999)
for i in range(EPOCHS):
    loss=Tensor(0)
    for j in range(BATCH_SIZE):
        x=random()*10
        y=5*x*x+307*x+1
        y_pred=a*x*x+b*x+c
        loss+=(y-y_pred)**2
    loss/=BATCH_SIZE
    print(f"{i},{loss.value},{a.value},{b.value},{c.value}")
    if loss.value<=0.001:
        break
    loss.backward()
    optimizer.step()
    optimizer.zerograd()
    scheduler.step()