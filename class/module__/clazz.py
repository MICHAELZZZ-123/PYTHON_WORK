food2energy={"apple":2,"sausage":5,"cake":8,"carrot":1,"steak":10,"fish":4}
poison=["chocolate","grape","onion","avocado","caffeine"]
class Dog:
    def __init__(self,name,age,gender="male",energy=10):
        self.name=name
        self.age=age
        self.life=True
        self.energy=energy
        self.gender=gender if gender=="female" else "male"
    def sit(self):
        if self.life==False:
            print(f"Your dog is already dead, you cannot feed {"her" if self.gender=="female" else "him"} .")
            return
        if self.energy<3:
            print("Too weak to move.")
        else: 
            self.energy-=1
            print(f"{self.name} is now sitting.")
    def roll_over(self):
        if self.life==False:
            print(f"Your dog is already dead, you cannot feed {"her" if self.gender=="female" else "him"} .")
            return
        if self.energy<3:
            print("Too weak to move.")
            return
        self.energy-=2
        print(f"{self.name} rolled over!")
    def eat(self,food):
        if self.life==False:
            print(f"Your dog is already dead, you cannot feed {"her" if self.gender=="female" else "him"}.")
            return
        if food in poison:
            print("Your dog died.")
            self.life=False
            return    
        if food not in food2energy:
            print("This is not food!")
            return
        self.energy+=food2energy[food]
if __name__=="__main__":
    my_dog=Dog('Willie',6)
    her_dog=Dog('Lucy',3)
    my_dog.sit()
    print(my_dog.energy)
    #my_dog=None
    #my_dog.sit()
    my_dog.roll_over()
    my_dog.roll_over()
    my_dog.roll_over()
    my_dog.roll_over()
    my_dog.roll_over()
    my_dog.eat("carrot")
    print(my_dog.energy)
    my_dog.eat("computer")
    my_dog.eat(None)
    print("="*60)
    chocolate=Dog("Chocolate",5,"chocolate")
    chocolate.eat(None)
    chocolate.eat("chocolate")
    chocolate.roll_over()