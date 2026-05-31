#### LaTeX 数学公式基础

##### 基本语法结构

* ###### 命令
  以反斜杠\\开头
  如 \alpha、\sum
* ###### 参数
  用花括号 {} 包围
  如 \frac{a}{b}
* ###### 下标
  使用 _
  如 x_1
* ###### 上标
  使用 ^
  如 x^2
* ###### 分组
  用花括号将多个字符组合
  如 x_{i+1}

##### 常用命令

* ###### 希腊字母
  \alpha, \beta, \gamma
* ###### 求和、乘积、积分
  \sum, \prod, \int
* ###### 分数
  \frac{分子}{分母}
* ###### 平方根
  \sqrt{表达式}
* ###### n次根
  \sqrt[n]{表达式}

#### 行内公式与块级公式

##### 行内公式

函数$f(x)=x^2+2x+1$.

##### 块级公式

$$E=mc^2$$

##### 多行公式
$$
  \begin{align}
  f(x)&=ax^2+bx+c\\
  f'(x)&=2ax+\\
  f''(x)&=2a\\
  \end{align}
$$
[^解释1]
[^解释1]:* 对齐`&`后面的符号
    * `\\`用于换行

#### 常用数学符号

##### 基本运算符号

* 加减乘除：+, -, \times, \div → $+$,$-$,$\times$,$\div$
* 分数：\frac{a}{b} → $\frac{a}{b}$
* 根号：\sqrt{x}, \sqrt[n]{x} → $\sqrt{x}$, $\sqrt[n]{x}$
* 指数：x^2, e^{i\pi} → $x^2$, $e^{i\pi}$

##### 比较符号

* 等于（不等于，恒等于）：=, \neq, \equiv → $=$, $\neq$, $\equiv$
* 大小：<, >, \leq, \geq → $<$, $>$, $\leq$, $\geq$
* 约等于：\approx, \sim → $\approx$, $\sim$

##### 集合符号

* 属于：\in, \notin → $\in$, $\notin$
* 包含：\subset, \supset → $\subset$, $\supset$
* 交并：\cap, \cup → $\cap$, $\cup$
* 空集：\emptyset → $\emptyset$

##### 希腊字母

|小写|大写|LaTeX|
|---|---|---|
|$\alpha$|$\Alpha$|\alpha|
|$\beta$|$\Beta$|\beta|
|$\gamma$|$\Gamma$|\gamma|
|$\delta$|$\Delta$|\delta|
|$\epsilon$|$\Epsilon$|\epsilon|
|$\theta$|$\Theta$|\theta|
|$\lambda$|$\Lambda$|\lambda|
|$\mu$|$\Mu$|\mu|
|$\nu$|$\Nu$|\nu|
|$\omicron$|$\Omicron$|\omicron|
|$\pi$|$\Pi$|\pi|
|$\rho$|$\Rho$|\rho|
|$\sigma$|$\Sigma$|\sigma|
|$\tau$|$\Tau$|\tau|
|$\phi$|$\Phi$|\phi|
|$\omega$|$\Omega$|\omega|

[^解释2]
[^解释2]:小写希腊字母命令的首字母大写就是大写希腊字母

##### 特殊函数和符号

* 三角函数：\sin, \cos, \tan → $\sin{\theta}$
* 对数：\log, \ln → $\ln{x}$
* 极限：\lim_{x \to 0} → $\lim_{x \to 0}$
* 求和：\sum_{i=1}^{n} → $\sum_{i=1}^{n}$
* 连乘：\prod_{i=1}^{n} → $\prod_{i=1}^{n}$
* 积分：\int_{a}^{b} → $\int_{a}^{b}$
* 无穷：\infin或\infty → $\infin$,$\infty$

##### 矩阵表示

###### 使用matrix环境

$$
    \begin{pmatrix}
    a & b \\
    c & d
    \end{pmatrix}
$$

###### 不同括号类型的矩阵

圆括号pmatrix
方括号bmatrix
行列式vmatrix