import numpy as np
import tensor
X=tensor.Tensor(np.array([[1,2],[3,4]]))
A=tensor.Tensor(np.array([[5,6]]))
y=X+A
y.backward()
print(X.grad)
C=tensor.Tensor(np.array([[-2,-1],[1,2]]))
z=C.ReLU()
z.backward()
print(C.grad)
W1=tensor.Tensor(np.random.rand(1,20))
b1=tensor.Tensor(np.random.rand(20,))
W2=tensor.Tensor(np.random.rand(20,10))
b2=tensor.Tensor(np.random.rand(10,))
W3=tensor.Tensor(np.random.rand(10,1))
b3=tensor.Tensor(np.random.rand(1,))
params=[W1,W2,W3,b1,b2,b3]
for i in range(500000):
    X=tensor.Tensor(np.random.uniform(-50,50,(10,1)))
    Y=tensor.Tensor(np.sin(X.value)+1)
    h1=(X@W1+b1).ReLU()
    h2=(h1@W2+b2).ReLU()
    Y_pred=(h2@W3+b3)
    loss=Y+Y_pred*(-1)
    loss*=loss
    loss=loss.mean()
    loss.backward()
    for p in params:
        p.value+=p.grad*-0.001
        p.grad.fill(0)
    print(loss.value)