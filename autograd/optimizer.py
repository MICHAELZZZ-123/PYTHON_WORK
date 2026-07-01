class SGD:
    def __init__(self,params,LR):
        self.params=params
        self.lr=LR
    def clip(self,t):
        if t<-1:
            return -1
        elif t>1:
            return 1
        else:
            return t
    def zerograd(self):
        for p in self.params:
            p.grad=0
    def step(self):
        for t in self.params:
            t.value-=self.lr*self.clip(t.grad)