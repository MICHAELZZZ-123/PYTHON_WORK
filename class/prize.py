import random
use=dict()
num=56453
i=0
while True:
    x=random.randint(10000,99999)
    if x==num:
        i+=1
        print("You won!")
        print(f"You guessed {i} times.")
        break
    else:
        if x in use:
            use[x]+=1
            continue
        use[x]=1
        i+=1
for number, times in use.items():
    if times>=4:
        print(f"{number}:{times}")
import calendar

c = calendar.TextCalendar(calendar.SUNDAY)
c.prmonth(2026, 1)