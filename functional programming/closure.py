def f(_type):
    if _type=='even':
        def even(A):
            B=[]
            for num in A:
                if num%2==0:
                    B.append(num)
            return B
        return even
    elif _type=='odd':
        def odd(A):
            B=[]
            for num in A:
                if num%2!=0:
                    B.append(num)
            return B
        return odd
A=[32,5,12,3,8,7,9]
print(f('even')(A))
print(f('odd')(A))