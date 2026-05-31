def fa(x):
    return x
print(fa(10))
def fb(x):
    return x*x
def fc(x,y):
    ans=1
    for i in range(y):
        ans*=x
    return ans
print(fc(2,3))
def fd(x,y):
    return x**y
def fe(x,y=1):
    return x**y
print(fe(10))
def ff(x,y,z):
    ans=x**y
    print(ans)
    ans*=x**2+y**2+z**2
    return ans
print(ff(10,2,1))
def fj(*nums):
    ans=0
    for num in nums:
        ans+=num
    return ans
print(fj(1,2,3,4,5))
def fk(x,y=1,*z,w=10):
    ans=x**y
    ans+=fj(*z)
    return ans
# print(fk(w=3,x=10,y=3,z=1,2,3,4,5))
def fm(z,x=1,y=2):
    return x+y+z
def fn(**kw):
    for k,v in kw.items():
        print(f"{k} => {v}")
fn(gender="male",age=18,hobby=["reading","swimming"])
def fz(x,y=10,*n,**kw):
    start=x**kw.get("a",1)
    sum=0
    for i in n:
        sum+=i**2
    ans=start*(kw.get("b",10)*y+sum)
    return ans
print(fz(2,10,5,10,a=3,b=7))
print(fz(1))
def fq(x,y=10):
    return x+y
print(fq(y=10,x=5))