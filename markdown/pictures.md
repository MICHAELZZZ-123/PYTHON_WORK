![替代文字，不显示](//markdown/ODF.png)
![B站](//markdown/ODF.png "标题：Bilibili")
#### 相对路径
![飞船](../alien_invasion/assets/ship.png)
![B站小电视](./ODF.png)
#### 绝对路径
![Ferrari_Daytona_SP3](C:\Users\Sophia\Desktop\壁纸\2022-Ferrari-Daytona-SP3-001-1600.jpg)
==无法正常显示==

#### 直接引用网络图片
![Ferrari_Daytona_SP3](https://cdn.ferrari.com/cms/network/media/img/resize/6194ccb766823f3b5aad1a58-ferrari-daytona-sp3-design-focus-1?width=1920&height=1080)
#### 使用变量
[Ferrari_Daytona_SP3][1]

[1]:https://www.wsupercars.com/wallpapers-regular/Ferrari/2022-Ferrari-Daytona-SP3-011-1600.jpg
==无法正常显示==

![Unsplash 图片](https://images.unsplash.com/photo-1506905925346-21bda4d32df4)

==为什么断网时图片仍能正常显示🤣==

![Alt文本（在图片无法显示时提供替代信息）：飞船](../alien_invasion/assets/ship.png)

#### 图片尺寸控制

##### 使用 HTML img 标签

<img src="../alien_invasion/assets/ship.png" alt="飞船" width="300" height="200">

> 确定图片长宽，页面较小时沿一方向等比例缩放

<img src="../alien_invasion/assets/ship.png" alt="飞船" width="50%">

> 确定图片在页面中的宽度占比

<img src="../alien_invasion/assets/ship.png" alt="飞船" style="width: 300px; height: auto;">

> 确定一方向的长度，另一方向按原长宽比自动缩放，页面较小时保持原比例缩放

> 另一种缩放方式
> <img src="../alien_invasion/assets/ship.png" alt="飞船" width="50">
>> 好像是规定图片相对原图的缩放百分比（？）

##### 响应式图片

<img src="../alien_invasion/assets/ship.png" alt="飞船"  style="max-width: 100%; height: auto;">

> 规定图片能够占整个页面宽度的最大比例，如果原图大于此比例则按原比例缩放，否则展示原图

##### 图片对齐
<!--居中对齐-->
<div align="center">
<img src="../alien_invasion/assets/ship.png" alt="居中图片" width="50">
</div>

<!--左对齐（默认）-->
<img src="../alien_invasion/assets/ship.png" alt="左对齐图片" width="100" style="float:left;margin-right:50px;">

> ==↑最后两个参数不理解
&nbsp;没搞懂这种对齐的位置逻辑？==

<div align="left">
<img src="../alien_invasion/assets/ship.png" alt="左对齐图片" width="100">
</div>

> 以及这种左对齐为什么不行

<!--右对齐-->
<img src="../alien_invasion/assets/ship.png" alt="右对齐图片" style="float: right; margin-left: 20px;">

#### 高级用法

##### 图片链接组合

[![bilibili](//markdown/ODF.png)](https://bilibili.com "哔哩哔哩 (゜-゜)つロ 干杯~")

##### 相对路径与绝对路径
# ?