import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

# 读取Excel数据并清洗
df = pd.read_excel(r'D:\科研项目\科研项目\04 Study Ⅳ-城市热韧性-干子刊\paper\Data\Whole\model_data.xlsx')  # 请修改为您的文件名
data = df.iloc[:, [1, 3]].dropna()    # 选择第3列和第8列，并删除空值

X = data.iloc[:, 0].values.reshape(-1, 1)  # 自变量（第三列）
y = data.iloc[:, 1].values                 # 因变量（第八列）

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 训练线性回归模型
model = LinearRegression()
model.fit(X_train, y_train)

# 预测结果
y_train_pred = model.predict(X_train)
y_test_pred = model.predict(X_test)

# 图像1：实际值 vs 预测值散点图
plt.figure(figsize=(10, 5))
plt.scatter(y_train, y_train_pred, c='blue', edgecolors='k', label='Train', alpha=0.7)
plt.scatter(y_test, y_test_pred, c='red', edgecolors='k', label='Test', alpha=0.7)
plt.plot([min(y), max(y)], [min(y), max(y)], 'k--', lw=2)
plt.xlabel('Actual Values')
plt.ylabel('Predicted Values')
plt.title('Actual vs Predicted Values')
plt.legend()
plt.grid(True)
plt.show()

# 图像2：拟合曲线及散点图
plt.figure(figsize=(10, 5))

# 绘制所有数据点
plt.scatter(X, y, c='green', edgecolors='k', label='Data Points', alpha=0.6)

# 生成拟合曲线
X_fit = np.linspace(X.min(), X.max(), 100).reshape(-1, 1)
y_fit = model.predict(X_fit)
plt.plot(X_fit, y_fit, 'r-', lw=2, label='Regression Line')

# 添加回归方程和R²
equation = f'y = {model.intercept_:.2f} + {model.coef_[0]:.2f}x'
r2 = r2_score(y, model.predict(X))
plt.text(0.05, 0.95,
         f'{equation}\nR² = {r2:.2f}',
         transform=plt.gca().transAxes,
         verticalalignment='top')

plt.xlabel('Independent Variable (Column 3)')
plt.ylabel('Dependent Variable (Column 8)')
plt.title('Linear Regression Fit')
plt.legend()
plt.grid(True)
plt.show()