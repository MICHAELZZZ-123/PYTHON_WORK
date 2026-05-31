import matplotlib.pyplot as plt
plt.style.use('seaborn-v0_8')
x_values=range(0,1001)
y_values = [x**2 for x in x_values]
fig,ax=plt.subplots()
ax.scatter(x_values,y_values,c=y_values,cmap=plt.cm.Blues,s=5)
ax.axis([0,1100,0,1_100_000])
ax.ticklabel_format(style='plain')
ax.set_title("Square Numbers",fontsize=12)
ax.set_xlabel("Value",fontsize=8)
ax.set_ylabel("Square of Value",fontsize=8)
ax.tick_params(labelsize=7)
plt.show()