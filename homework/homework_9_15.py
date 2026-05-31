import random
import homework_9_14
value={10:"a",11:"m",12:"n",13:"x",14:"z"}
def digit(num):
    if num<=9:
        return num
    else:
        return value[num]
times=0
while True:
    times+=1
    homework_9_14.my_ticket=[digit(random.randint(0,14)),digit(random.randint(0,14)),digit(random.randint(0,14)),digit(random.randint(0,14))]
    homework_9_14.compare()
    if homework_9_14.flag==True:
        print(f"You guessed {times} {"time" if times == 1 else "times"}.")
        break