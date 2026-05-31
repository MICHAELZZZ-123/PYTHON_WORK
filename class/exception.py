#1234=abcd
import math
# try:
#     a=int(input("请输入一个数字"))
#     print(a)
# except:
#     print("这不是一个数字")
class NewError(Exception):
    def __init__(self):
        super().__init__("这是一个新错误")
def ln(x):
    if x<=0:
        raise ValueError("x应该大于零")
    elif x>100:
        raise NewError()
    elif x==5:
        raise NameError()
    return math.log(x)
try:
    ln(5)
except ValueError:
    print("a")
except NewError:
    print("b")
except:
    print("c")
finally:
    print("shutdown")