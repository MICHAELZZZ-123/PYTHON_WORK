#f(x,y,z)和f(x)(y)(z)
class MysteryBox:
    def __init__(self,value):
        self.value=value
    def __call__(self,x):
        return MysteryBox(self.value+x)

a=MysteryBox(1)(2)(5).value
print(a)

class NewMysteryBox:
    def __init__(self,*values):
        self.values=values
    def __call__(self,*_values):
        return NewMysteryBox(*(self.values+_values))
    def test(self):
        print(self.values)
NewMysteryBox(1,2,3,4)(5)(8).test()

#f接收变长参数
#z(f)=ff(ff是柯里化的)
#ff(1)(2)(3).value=ff(1,2)(3).value=f(1,2,3)
def z(f):
    def ff(*args):
        class Inner:
            def __call__(self, *_args):
                return ff(*(args+_args))
            def value(self):
                return f(*args)
        return Inner()
    return ff
def my_sum(*args):
    total = 0
    for num in args:
        total += num
    return total
f_=z(my_sum)
print(f_(1)(5)(3).value(),f_(1,5)(3).value())

def z2(f):
    def ff(*args):
        def op(*_args):
            return ff(*(args+_args))
        op.value=lambda:f(*args)
        return op
    return ff
f_=z2(my_sum)
print(f_(1)(5)(3).value(),f_(1,5)(3).value())