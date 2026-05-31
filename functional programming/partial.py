# from functools import partial

# default_send = partial(send, retries=3, timeout=5)
# default_send(url, payload)

def test(*args,**kw):
    print(args,kw)
def my_partial(func,*args,**kw):
    def _func(*_args,**_kw):
        new_args=args+_args
        new_kw=kw|_kw
        func(*new_args,**new_kw)
    return _func
f=my_partial(test,2401,a=1)
f(1,2,3,a=4)
f(4,5,6,7,c=8)