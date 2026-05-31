class Restaurant:
    def __init__(self,name,type):
        self.restaurant_name=name
        self.cuisine_type=type
    def describe_restaurant(self):
        print(f"The name of the restaurant is {self.restaurant_name}, it serves {self.cuisine_type}.")
    def open_restaurant(self):
        print(f"{self.restaurant_name} is open.")
if __name__=="__main__":
    restaurant=Restaurant("KFC","fast food")
    print(restaurant.restaurant_name)
    print(restaurant.cuisine_type)
    restaurant.describe_restaurant()
    restaurant.open_restaurant()