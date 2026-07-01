from math import cos

class StepLR:
    def __init__(self,optimizer,lr_period,lr_decay):
        self.optimizer=optimizer
        self.lr_period=lr_period
        self.lr_decay=lr_decay
        self.count=0
    def step(self):
        self.count+=1
        if self.count==self.lr_period:
            self.count=0
            self.optimizer.lr*=self.lr_decay

class ExponentialLR:
    def __init__(self,optimizer,lr_gamma):
        self.optimizer=optimizer
        self.gamma=lr_gamma
    def step(self):
        self.optimizer.lr*=self.gamma

class CosineLR:
    def __init__(self,optimizer,max_lr,min_lr,delta):
        self.optimizer=optimizer
        self.min_lr=min_lr
        self.k=max_lr-min_lr
        self.delta=delta
        self.x=0
    def step(self):
        self.x+=self.delta
        self.optimizer.lr=self.min_lr+(1+cos(self.x)/2)*self.k