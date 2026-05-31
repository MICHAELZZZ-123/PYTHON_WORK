import random
import time
c=10000
def timer(prefix=None):
    def _timer(func):
        def g(*args,**kwargs):
            s_time=time.time()
            ans=func(*args,**kwargs)
            e_time=time.time()
            print(f"{prefix} costs {e_time-s_time} seconds")
            return ans
        return g
    return _timer
@timer("function a")
def f(a):
    t=10+random.random()*(c-10)
    time.sleep(t/1000)
    b=a**a
    return b
f(10)
@timer
def g(a):
    t=10+random.random()*(c-10)
    time.sleep(t/1000)
    b=a**a
    return b
@timer
def h(a):
    t=10+random.random()*(c-10)
    time.sleep(t/1000)
    b=a**a
    return b
@timer
def j(a):
    t=10+random.random()*(c-10)
    time.sleep(t/1000)
    b=a**a
    return b
@timer
def k(a):
    t=10+random.random()*(c-10)
    time.sleep(t/1000)
    b=a**a
    return b
@timer
def l(a):
    t=10+random.random()*(c-10)
    time.sleep(t/1000)
    b=a**a
    return b
@timer
def m(a):
    t=10+random.random()*(c-10)
    time.sleep(t/1000)
    b=a**a
    return b