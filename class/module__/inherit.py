# class Object:
#     def __init__(self,space,pos):
#         self.space=space
#         self.pos=pos
# class Life:
#     def __init__(self,space,living,age,energy=10,pos=(0,0,0)):
#         self.space=space
#         self.living=living
#         self.age=age
#         self.energy=energy
#         self.pos=pos
#     def get_energy(self,num):
#         self.energy+=num
#     def consume_energy(self,num):
#         self.energy-=num
# class Animal:
#     def __init__(self,space,living,age,energy=10,pos=(0,0,0)):
#         self.space=space
#         self.living=living
#         self.age=age
#         self.energy=energy
#         self.pos=pos
#     def get_energy(self,num):
#         self.energy+=num
#     def consume_energy(self,num):
#         self.energy-=num
#     def move(self,delta):
#         x=self.pos[0]+delta[0]
#         y=self.pos[1]+delta[1]
#         z=self.pos[2]+delta[2]
#         self.pos=(x,y,z)
#         self.consume_energy(3)
#     def eat(self,food):
#         self.get_energy(5)
from object__ import Object
class Life(Object):
    def __init__(self, space, pos,energy=10):
        super().__init__(space, pos)
        self.energy=energy
        self.living=True
    def get_energy(self,num):
        self.energy+=num
    def consume_energy(self,num):
        self.energy-=num
        if self.energy<=0:
            self.living=False
class Animal(Life):
    def __init__(self, space, pos, gender, energy=10):
        super().__init__(space, pos, energy)
        self.gender=gender
    def move(self,delta):
        x=self.pos[0]+delta[0]
        y=self.pos[1]+delta[1]
        z=self.pos[2]+delta[2]
        self.pos=(x,y,z)
        self.consume_energy(3)
    def eat(self,food):
        self.get_energy(5)
        print(f"This animal ate {food}, its current energy is {self.energy}")
class Dog(Animal):
    def __init__(self, space, pos, gender):
        super().__init__(space, pos, gender, 50)
    def bark(self):
        self.consume_energy(2)
class Human(Animal):
    def __init__(self, space, pos, gender, name, skin_color, pet=None):
        super().__init__(space, pos, gender, 100)
        self.name=name
        self.skin_color=skin_color
        self.knowledge=""
        self.pet=pet
    def eat(self,food):
        self.get_energy(5)
        print(f"This human ate {food}, its current energy is {self.energy}")
    def talk(self, sentence):
        print(f"{self.name} says: {sentence}")
    def read(self, new_knowledge):
        self.knowledge+=new_knowledge
    def write(self):
        print(self.knowledge)
    def self_introduce(self):
        pron="he" if self.gender=="male" else "she"
        print(f"This is {self.name}, {pron} is a {self.skin_color} person, {pron} is in {self.pos}, {pron} takes up {self.space} m^3, {pron} has {self.knowledge}, {pron} has {self.energy} points of energy.")
class Asian(Human):
    def __init__(self, space, pos, gender, name, pet=None):
        super().__init__(space, pos, gender, name, "yellow", pet)
    def use_chopsticks(self):
        self.consume_energy(0.1)
        print("🥢")
class You(Asian):
    def __init__(self, space, pos):
        super().__init__(space, pos, "male", "zgq", Dog(0.5, (100,90,100), "male"))
    def play_badminton(self):
        print("🏸")
        self.consume_energy(10)