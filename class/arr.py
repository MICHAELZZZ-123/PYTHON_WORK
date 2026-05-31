a=[]
a.append(5)
a.append(5)
a.append(5)
a.append(6)
a.insert(0,4)
b=a
a.reverse()
print(a,b)
b.remove(5)
print(a)
del a[0]
print(b)
print(a.pop(2))
print(b)
print("="*20)
# y=a.pop()
# print(y)
# a.append(y)
print(b[len(a)-1])
print(a[-1])
foods=["饭","面","粥","菜","汤","肉","鱼"]
主食=foods[:2]
print(主食)
副食=foods[3:]
print(副食)
print(foods)
食物=foods[:]
食物.append("水果")
print(foods,食物)