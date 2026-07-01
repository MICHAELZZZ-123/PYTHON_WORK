from math import sin,pi
from random import random,normalvariate
from tensor import Tensor
from optimizer import SGD
from lr_scheduler import StepLR

N=100
BATCH_SIZE=8
EPOCHS=400000
LR=0.5
params=[Tensor(normalvariate())]
for i in range(3*N):
    params.append(Tensor(normalvariate()))
optimizer=SGD(params,LR)
scheduler=StepLR(optimizer,50,0.99)
def infer(x):
    x-=(x//2*pi)*2*pi
    result=params[0]
    for i in range(1,3*N+1,3):
        v=params[i]
        w=params[i+1]
        b=params[i+2]
        result+=v*(w*x+b).tanh()
    return result
for i in range(EPOCHS):
    loss=Tensor(0)
    for j in range(BATCH_SIZE):
        x=random()*6.28
        y=sin(x)
        y_pred=infer(x)
        loss+=(y-y_pred)**2
    loss/=BATCH_SIZE
    print(f"{i},{loss.value}")
    if loss.value<=0.001:
        break
    loss.backward()
    optimizer.step()
    optimizer.zerograd()
    scheduler.step()