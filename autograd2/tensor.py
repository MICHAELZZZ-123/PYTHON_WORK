import numpy as np
from typing import List
from typing import List, Union, Tuple

class Tensor:
    def __init__(self,value:np.ndarray,parent:list[Tensor]=[]):
        self.value=value
        self.parent=parent
        self.shape=value.shape
        self.grad=np.zeros(self.shape)
        self.compute_parent_grad=lambda:None
    def backward(self):
        self.grad.fill(1)
        topo=topological_sort(self,)
        for t in reversed(topo):
            t.compute_parent_grad()
    def __add__(self, other):
        if not isinstance(other,Tensor):
            other=Tensor(other)
        ans=Tensor(self.value+other.value,[self, other])
        def __compute_grad():
            self.grad+=unbroadcast(ans.grad,self.shape)
            other.grad+=unbroadcast(ans.grad,other.shape)
        ans.compute_parent_grad = __compute_grad
        return ans
    def __mul__(self,other):
        if not isinstance(other,Tensor):
            m=np.full(self.shape,other)
            other=Tensor(m)
        ans=Tensor(np.multiply(self.value,other.value),[self,other])
        def __compute_grad():
            self.grad+=np.multiply(other.value,ans.grad)
            other.grad+=np.multiply(self.value,ans.grad)
        ans.compute_parent_grad=__compute_grad
        return ans
    def __matmul__(self,other:Tensor):
        ans=Tensor(np.matmul(self.value,other.value),[self,other])
        def __compute_grad():
            self.grad+=np.matmul(ans.grad,other.value.T)
            other.grad+=np.matmul(self.value.T,ans.grad)
        ans.compute_parent_grad=__compute_grad
        return ans
    def ReLU(self):
        ans=Tensor(np.maximum(0,self.value),[self])
        def __compute_grad():
            self.grad+=ans.grad*(self.value>0)
        ans.compute_parent_grad=__compute_grad
        return ans
    def __truediv__(self, other):
        if not isinstance(other, Tensor):
            other = Tensor(np.full(self.shape, other))
        return self.__mul__(other.__pow__(-1))
    
    def __pow__(self, power):
        if not isinstance(power, (int, float)):
            raise ValueError("Power must be a scalar")
        ans = Tensor(self.value ** power, [self])
        
        def __compute_grad():
            self.grad += power * (self.value ** (power - 1)) * ans.grad
            
        ans.compute_parent_grad = __compute_grad
        return ans
    
    def mean(self, axis: Union[int, Tuple[int, ...]] = None, keepdims: bool = False):
        """
        计算张量的均值
        
        Args:
            axis: 沿着哪个轴计算均值。如果为None，则计算所有元素的均值
            keepdims: 是否保持维度。如果为True，结果张量的维度与输入相同（大小为1的维度）
        
        Returns:
            均值张量
        """
        # 计算均值
        if axis is None:
            # 计算所有元素的均值
            mean_value = np.mean(self.value)
            # 保存用于反向传播的维度信息
            total_elements = self.value.size
            ans = Tensor(np.array(mean_value), [self])
            
            def __compute_grad():
                # 梯度是1/N * ans.grad，扩展到原始形状
                self.grad += (ans.grad / total_elements) * np.ones_like(self.value)
        else:
            # 沿着指定轴计算均值
            mean_value = np.mean(self.value, axis=axis, keepdims=keepdims)
            ans = Tensor(mean_value, [self])
            
            def __compute_grad():
                # 计算每个维度上的元素数量
                # 首先得到保持维度的形状
                if keepdims:
                    # 如果keepdims=True，直接使用ans.grad的形状
                    grad_expanded = ans.grad
                else:
                    # 如果keepdims=False，需要恢复被reduce的维度
                    # 创建一个与self.shape相同形状的全1数组，然后在指定维度上扩展ans.grad
                    grad_expanded = ans.grad
                    # 在axis指定的维度上插入维度
                    for ax in sorted(axis) if isinstance(axis, tuple) else [axis]:
                        grad_expanded = np.expand_dims(grad_expanded, ax)
                
                # 计算每个维度上的元素数量（用于平均）
                if isinstance(axis, int):
                    size = self.shape[axis]
                else:
                    # 对于多个轴，计算这些轴上的元素总数
                    size = 1
                    for ax in axis:
                        size *= self.shape[ax]
                
                # 梯度是 (1/size) * ans.grad，扩展到原始形状
                # 需要将grad_expanded广播到self.shape
                self.grad += (grad_expanded / size) * np.ones_like(self.value)
                
        ans.compute_parent_grad = __compute_grad
        return ans
    
    def sum(self, axis: Union[int, Tuple[int, ...]] = None, keepdims: bool = False):
        """
        计算张量的和
        
        Args:
            axis: 沿着哪个轴求和。如果为None，则计算所有元素的和
            keepdims: 是否保持维度
        
        Returns:
            求和张量
        """
        if axis is None:
            sum_value = np.sum(self.value)
            ans = Tensor(np.array(sum_value), [self])
            
            def __compute_grad():
                self.grad += ans.grad * np.ones_like(self.value)
        else:
            sum_value = np.sum(self.value, axis=axis, keepdims=keepdims)
            ans = Tensor(sum_value, [self])
            
            def __compute_grad():
                if keepdims:
                    grad_expanded = ans.grad
                else:
                    grad_expanded = ans.grad
                    for ax in sorted(axis) if isinstance(axis, tuple) else [axis]:
                        grad_expanded = np.expand_dims(grad_expanded, ax)
                
                self.grad += grad_expanded * np.ones_like(self.value)
                
        ans.compute_parent_grad = __compute_grad
        return ans
    
    def __neg__(self):
        """负操作"""
        return self.__mul__(-1)

def unbroadcast(grad:np.ndarray,target_shape:tuple)->np.ndarray:
    grad=np.asarray(grad, dtype=float)

    # 标量
    if target_shape == ():
        return np.asarray(grad.sum())

    # 去掉前向广播时多出来的维度
    while grad.ndim > len(target_shape):
        grad = grad.sum(axis=0)

    # 原 Tensor 某一维为 1，说明该维可能被广播过
    for axis, size in enumerate(target_shape):
        if size == 1 and grad.shape[axis] != 1:
            grad = grad.sum(axis=axis, keepdims=True)

    return grad.reshape(target_shape)

def topological_sort(root: 'Tensor') -> List['Tensor']:
    visited = set()
    order = []
    def dfs(node: 'Tensor'):
        if node in visited:
            return
        visited.add(node)
        for parent in node.parent:
            dfs(parent)
        order.append(node)
    dfs(root)
    return order