print("Hello, World!")
x=6
print(f"The result is {x}")
y=1.0
b=True
s='abc'
if x>10:
    print("x is big")
elif 5<x<=10:
    print("x is medium")
else:
    print("x is small")
a=[1,2,3,"a",False,5.11]
for item in a:
    print(item)
print(a[0])
for i in range(len(a)):
    print(f"{i=},v={a[i]}")
for i in range(10,2,-2):
    print(i)
j=10
while j>2:
    print(j)
    j-=2 
print("="*60)
k=0
while True:
    if k<=5:
        k+=1
        continue
    print(k)
    k+=1
    if k==11:
        break
n=10
m="10"
p=str(n)+m
print(int(p,2))