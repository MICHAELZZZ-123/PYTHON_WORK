import torch
from data import Minist

ds=Minist(30)
# assert ds.has_next()
# X,Y=ds.next()
# print(Y)
W1=(torch.randn(784,256)*(2/784)**0.5).requires_grad_().to(dtype=torch.float32)
b1=torch.zeros(256,requires_grad=True).to(dtype=torch.float32)
W2=(torch.randn(256,64)*(2/256)**0.5).requires_grad_().to(dtype=torch.float32)
b2=torch.zeros(64,requires_grad=True).to(dtype=torch.float32)
W3=(torch.randn(64,10)*(2/64)**0.5).requires_grad_().to(dtype=torch.float32)
b3=torch.zeros(10,requires_grad=True).to(dtype=torch.float32)
paremeters=[W1,b1,W2,b2,W3,b3]
def forward(X):
    h1=torch.relu(X@W1+b1)
    h2=torch.relu(h1@W2+b2)
    logits=h2@W3+b3
    return logits
# X,Y=ds.next()
# X=X.to(dtype=torch.float32)
# logits=forward(X)
# print(logits.shape)