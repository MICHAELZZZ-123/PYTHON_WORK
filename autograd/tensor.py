from math import log,sin,cos,tanh
from typing import List

from typeguard import value

def topological_sort(root: 'Tensor') -> List['Tensor']:
    """返回从叶子到根（依赖先于使用者）的拓扑排序列表"""
    visited = set()
    order = []
    
    def dfs(node: 'Tensor'):
        if node in visited:
            return
        visited.add(node)
        # 遍历所有父节点（即生成该节点的输入张量）
        for parent in node.parent:   # 访问私有属性，仅用于示例
            dfs(parent)
        order.append(node)
    
    dfs(root)
    return order

class Tensor:
    def __init__(self,value,parent:tuple[Tensor]=()):
        if not isinstance(parent,tuple):
            raise BaseException(f"parent is not tuple, value={self.value}")
        self.value=value
        self.parent=parent
        self.grad=0
        self.compute_parent_grad=lambda:None
    def backward(self):
        self.grad=1
        topo=topological_sort(self,)
        for t in reversed(topo):
            t.compute_parent_grad()
    def __neg__(self):
        return self*-1
    def __add__(self, other):
        if isinstance(other,Tensor):
            ans=Tensor(self.value+other.value,(self,other))
        else:
            ans=Tensor(self.value+other,(self,))
        def __compute_grad():
            self.grad+=1*ans.grad
            if isinstance(other,Tensor):
                other.grad+=1*ans.grad
        ans.compute_parent_grad=__compute_grad
        return ans
    def __radd__(self, other):
        return self+other
    def __mul__(self, other):
        if isinstance(other,Tensor):
            ans=Tensor(self.value*other.value,(self,other))
        else:
            ans=Tensor(self.value*other,(self,))
        def __compute_grad():
            if isinstance(other,Tensor):
                self.grad+=other.value*ans.grad
                other.grad+=self.value*ans.grad
            else:
                self.grad+=other*ans.grad
        ans.compute_parent_grad=__compute_grad
        return ans
    def __rmul__(self, other):
        return self*other
    def __sub__(self, other):
        return self+(-other)
    def __rsub__(self, other):
        return (-self)+other
    def __str__(self):
        return f"value={self.value}, parent={self.parent}, grad={self.grad}"
    def __pow__(self, other):
        if isinstance(other,Tensor):
            ans=Tensor(self.value**other.value,(self,other))
        else:
            ans=Tensor(self.value**other,(self,))
        def __compute_grad():
            if isinstance(other,Tensor):
                self.grad+=other.value*(self.value**(other.value-1))*ans.grad
                other.grad+=log(self.value)*ans.value*ans.grad
            else:
                self.grad+=other*(self.value**(other-1))*ans.grad
        ans.compute_parent_grad=__compute_grad
        return ans
    def __rpow__(self, other):
        ans=Tensor(other**self.value,(self,))
        def __compute_grad():
            self.grad+=log(other)*ans.value*ans.grad
        ans.compute_parent_grad=__compute_grad
        return ans
    def __truediv__(self, other):
        return self*(other**(-1))
    def __rtruediv__(self, other):
        return self**(-1)*other
    def ReLU(self):
        v=self.value
        ans=Tensor(v if v>0 else 0,(self,))
        def __compute_grad():
            self.grad+=ans.grad*(1 if v>0 else 0)
        ans.compute_parent_grad=__compute_grad
        return ans
    def sin(self):
        v=self.value
        ans=Tensor(sin(v),(self,))
        def __compute_grad():
            self.grad+=ans.grad*cos(v)
        ans.compute_parent_grad=__compute_grad
        return ans
    def tanh(self):
        v=self.value
        ans=Tensor(tanh(v),(self,))
        def __compute_grad():
            self.grad+=ans.grad*(1-tanh(v)**2)
        ans.compute_parent_grad=__compute_grad
        return ans