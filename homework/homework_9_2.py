class Restaurant:
    def __init__(self,name,type):
        self.restaurant_name=name
        self.cuisine_type=type
    def describe_restaurant(self):
        print(f"The name of the restaurant is {self.restaurant_name}, it serves {self.cuisine_type}.")
    def open_restaurant(self):
        print(f"{self.restaurant_name} is open.")
restaurant_a=Restaurant("KFC","fast food")
restaurant_b=Restaurant("Pizza Hut","Italian food")
restaurant_c=Restaurant("Panda Express","Chinese food")
restaurant_a.describe_restaurant()
restaurant_b.describe_restaurant()
restaurant_c.describe_restaurant()