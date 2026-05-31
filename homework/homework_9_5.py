class User:
    def __init__(self,first_name,second_name,age,gender):
        self.first_name=first_name
        self.second_name=second_name
        self.age=age
        self.gender=gender
        self.login_attemps=0
    def describe_user(self):
        print(f"The user is {self.first_name} {self.second_name}, {"he" if self.gender=="male" else "she"} is {self.age} years old.")
    def greet_user(self):
        print(f"Hello, {"Mr." if self.gender=="male" else "Ms."} {self.first_name} {self.second_name}.")
    def increment_login_attempts(self):
        self.login_attemps+=1
    def reset_login_attempts(self):
        self.login_attemps=0
user1=User("John","Doe",30,"male")
user1.increment_login_attempts()
user1.increment_login_attempts()
user1.increment_login_attempts()
user1.increment_login_attempts()
user1.increment_login_attempts()
print(user1.login_attemps)
user1.reset_login_attempts()
print(user1.login_attemps)