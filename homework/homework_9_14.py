my_ticket=[]
digits=[0,1,2,3,4,5,6,7,8,9,"a","m","n","x","z"]
flag=False
def compare():
    global flag
    if my_ticket[0]==2 and my_ticket[1]==5 and my_ticket[2]=="n" and my_ticket[3]=="z":
        print("You won the prize!")
        flag=True