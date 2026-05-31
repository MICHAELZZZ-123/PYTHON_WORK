from functools import reduce
def f(x):
    return x**2
ff=lambda x:x**2
def g():
    return 10
gg=lambda:10
a=[3,5,6,9,23]
def square(a):
    b=[]
    for num in a:
        b.append(num**2)
    return b
c=list(map(lambda x:x**2,a))
c=[x**2 for x in a]
print(c)
def odd(a):
    b=[]
    for num in a:
        if num%2==1:
            b.append(num)
    return b
d=list(filter(lambda x:x%2==1,a))
d=[x for x in a if x%2==1]
print(d)
ans=reduce(lambda x,y:x*y,a)
print(ans)
k=lambda x:reduce(lambda x,y:x*y,range(1,x+1))
print(k(5))