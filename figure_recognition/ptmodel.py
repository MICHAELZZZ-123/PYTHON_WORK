import torch.nn as nn


class NumberTeller(nn.Module):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.W1=nn.Linear(784,512)
        self.W2=nn.Linear(512,256)
        self.W3=nn.Linear(256,128)
        self.W4=nn.Linear(128,10)
        self.activation=nn.ReLU()

    def forward(self,X):
        X=self.activation(self.W1(X))
        X=self.activation(self.W2(X))
        X=self.activation(self.W3(X))
        logits=self.W4(X)
        return logits
