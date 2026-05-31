from homework_9_1 import Restaurant
class NewRestaurant(Restaurant):
    def __init__(self, name, type, flavors):
        super().__init__(name, type)
        self.flavors=flavors
    def show_flavors(self):
        for flavor in self.flavors:
            print(f"This restaurant has {flavor} flavored ice cream.")
IceCreamStand=NewRestaurant("ColdStone","ice cream",["chocolate","vanilla","strawberry","matcha","mint","cookie","coffee","pistachio"])
IceCreamStand.show_flavors()