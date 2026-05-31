class User:
    def __init__(self,first_name,second_name,age,gender):
        self.first_name=first_name
        self.second_name=second_name
        self.age=age
        self.gender=gender
    def describe_user(self):
        print(f"The user is {self.first_name} {self.second_name}, {"he" if self.gender=="male" else "she"} is {self.age} years old.")
    def greet_user(self):
        print(f"Hello, {"Mr." if self.gender=="male" else "Ms."} {self.first_name} {self.second_name}.")
user1=User("John","Doe",30,"male")
user2=User("Jane","Smith",25,"female")
user3=User("Alice","Johnson",28,"female")
user4=User("Bob","Brown",35,"male")
user1.describe_user()
user1.greet_user()
user2.describe_user()
user2.greet_user()
user3.describe_user()
user3.greet_user()
user4.describe_user()
user4.greet_user()