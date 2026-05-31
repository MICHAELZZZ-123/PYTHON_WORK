d={}
d["gender"]="male"
d["age"]=18
print(d["gender"])
print(d.get("age",18))
# del d["gender"]
# print(d)
d["hobby"]=["reading","swimming","coding","running","traveling"]
d["school"]={"primary school":"Sunshine Primary School","middle school":"Greenwood Middle School"}
print(d)
for key in d:
    print(d[key])
print("*"*60)
for k,v in d.items():
    print(f"{k} => {v}")
d.update({"age":20})
print(d)
z=dict()