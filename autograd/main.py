from math import sin
from random import random
from tensor import Tensor


a=Tensor(random())
b=Tensor(random())
c=Tensor(random())
params=[a,b,c]
for i in range(400000):
    x=random()*10
    y=5*x*x+307*x+1
    y_pred=a*x*x+b*x+c
    loss=(y-y_pred)**2
    print(loss.value,a.value,b.value,c.value)
    loss.backward()
    for t in params:
        t.value-=0.0002*t.grad
        t.grad=0
    