import math
print(math.sin(0))
print(math.sin(math.pi/4))
print(math.sin(math.pi/2))
print(math.sin(2.0*math.pi))
print(0.1+0.2==0.3)
def factorial(x):
    if x==1:
        return 1
    else:
        return x*factorial(x-1)
def mysin(x,n=10):
    sum=0
    for i in range(1,n):
        sign=(-1)**(i+1)
        numerator=x**(2*i-1)
        denominator=factorial(2*i-1)
        sum+=sign*numerator/denominator
    return sum
print(mysin(0))
print(mysin(math.pi/4))
print(mysin(math.pi/2))
print(mysin(2.0*math.pi,40))