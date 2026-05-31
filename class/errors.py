# try:
#     print(5/0)
# except ZeroDivisionError:
#     print("You cannot divide by zero!")
class CannotBeBiggerThan100Error(ValueError):
    def __init__(self, divisor, *args):
        super().__init__(*args)
        self.divisor=divisor
def f(x) :
    if x==0:
        raise Exception()
    elif x>100:
        raise CannotBeBiggerThan100Error(x)
    return 5/x
try:
    print(f(0))
except CannotBeBiggerThan100Error as e:
    print(f"Cannot be bigger than 100, your value is {e.divisor}")
except Exception as e:
    print("You cannot divide by zero!")
print(f(5))