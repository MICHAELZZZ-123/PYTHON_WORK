import plotly.express as px
from settings import Die
die=Die()
results=[]
for roll_num in range(100):
    result=die.roll()
    results.append(result)
frequencies=[]
poss_results=range(1,die.num_sides+1)
for value in poss_results:
    frequency=results.count(value)
    frequencies.append(frequency)
fig=px.bar(x=poss_results,y=frequencies)
title="Results of rolling one D6 100 times"
labels={"x":"Result","y":"Frequency of Result"}
fig=px.bar(x=poss_results,y=frequencies,title=title,labels=labels)
fig.show()