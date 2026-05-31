cities={}
cities["Paris"]={"country":"France","population":2140526,"fact":"City of Light"}
cities["Madrid"]={"country":"Spain","population":3223334,"fact":"Home to the Prado Museum"}
cities["Rome"]={"country":"Italy","population":2873000,"fact":"Has a Colosseum" }
for city in cities:
    print(city,end=":\n")
    for info in cities[city]:
        print(f"{info}:{cities[city][info]}",end="  ")
    print()