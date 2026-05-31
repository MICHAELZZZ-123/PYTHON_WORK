cities={}
while(True):
    destination=str(input("If you could visit one place in the world, where would you go?"))
    if cities.get(destination)==None:
        cities[destination]=1
    else:
        cities[destination]+=1
    ans=str(input("Is that all? (Y/N)"))
    if ans=="Y":
        break
for city in cities:
    if cities[city]==1:
        print(f"{cities[city]} person would like to visit {city}.")
    else:
        print(f"{cities[city]} people would like to visit {city}.")
    