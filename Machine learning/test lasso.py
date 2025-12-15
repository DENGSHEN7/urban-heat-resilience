import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from sklearn.linear_model import LassoCV
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.preprocessing import StandardScaler

matplotlib.rcParams['font.family'] = 'SimHei'
matplotlib.rcParams['axes.unicode_minus'] = False

# === Step 1: 读取Excel数据 ===
file_path = r'D:\科学研究\Study Ⅳ\paper\Data\Whole\DATA FOR REGRESSION.xlsx'  # 替换为你的Excel路径
df = pd.read_excel(file_path)

# 取第5-8列作为自变量X，第9列为因变量y（注意Python从0开始计数）
X = df.iloc[:, 4:8]
y = df.iloc[:, 8]

# 标准化
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 划分数据集
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# === Step 3: 使用LassoCV自动调参 ===
lasso_cv = LassoCV(cv=5, random_state=42)  # 5折交叉验证
lasso_cv.fit(X_train, y_train)

# 自定义合理 alpha 范围
alphas = np.logspace(-2, 2, 100)
lasso_cv = LassoCV(alphas=alphas, cv=5, random_state=42)
lasso_cv.fit(X_train, y_train)

# 最佳alpha值
best_alpha = lasso_cv.alpha_
print(f"最优alpha: {best_alpha:.4f}")

# === Step 4: 用最优alpha建立最终模型 ===
lasso_best = LassoCV(alphas=[best_alpha], cv=5).fit(X_train, y_train)
y_pred = lasso_best.predict(X_test)

# === Step 5: 模型评估 ===
r2 = r2_score(y_test, y_pred)
mse = mean_squared_error(y_test, y_pred)
mae = mean_absolute_error(y_test, y_pred)

print(f"R²: {r2:.4f}")
print(f"MSE: {mse:.4f}")
print(f"MAE: {mae:.4f}")
print("Lasso系数:", lasso_best.coef_)
print("截距:", lasso_best.intercept_)

# === Step 6: 拟合图 ===
plt.figure(figsize=(6, 6))
plt.scatter(y_test, y_pred, color='blue', label='predict values')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2, label='Ideal fit line')
plt.xlabel('actual values')
plt.ylabel('predict values')
plt.title('Lasso regression：actual values vs predict values')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('lasso_fit_cv.png')
plt.show()

# === Step 7: 可选输出交叉验证路径 ===
plt.figure(figsize=(8, 5))
plt.plot(lasso_cv.alphas_, lasso_cv.mse_path_.mean(axis=1), marker='o')
plt.axvline(best_alpha, color='r', linestyle='--', label=f'最优α={best_alpha:.4f}')
plt.xlabel('alpha')
plt.ylabel('平均MSE')
plt.title('Lasso交叉验证：alpha vs MSE')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('lasso_cv_path.png')
plt.show()