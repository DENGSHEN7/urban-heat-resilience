import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.metrics import r2_score, mean_squared_error
import matplotlib.pyplot as plt

# 1. 读取Excel数据
file_path = r'D:\科学研究\Study Ⅳ\paper\Data\Whole\DATA FOR REGRESSION.xlsx'  # 替换为你的文件路径
df = pd.read_excel(file_path)

# 2. 提取特征和目标变量（假设第5到8列是X，第9列是Y）
X = df.iloc[:, 4:8].values
y = df.iloc[:, 8].values

# 3. 标准化自变量
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 4. 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# 5. 构建随机森林模型并进行网格搜索调参
param_grid = {
    'n_estimators': [100, 200, 300],
    'max_depth': [5, 10, None],
    'min_samples_split': [2, 5, 10]
}
rf = RandomForestRegressor(random_state=42)
grid_search = GridSearchCV(rf, param_grid, cv=5, scoring='r2', n_jobs=-1)
grid_search.fit(X_train, y_train)

# 6. 使用最优模型进行预测
best_model = grid_search.best_estimator_
y_pred = best_model.predict(X_test)

# 7. 模型评估
r2 = r2_score(y_test, y_pred)
mse = mean_squared_error(y_test, y_pred)
cv_scores = cross_val_score(best_model, X_scaled, y, cv=5)

print("Best parameters:", grid_search.best_params_)
print("R² score on test set:", r2)
print("Mean Squared Error on test set:", mse)
print("Cross-validation R² mean:", np.mean(cv_scores))

# 8. 拟合图：真实值 vs 预测值 royalblue
plt.figure(figsize=(6,6))
plt.scatter(y_test, y_pred, color='royalblue', edgecolors='k')
plt.plot([min(y_test), max(y_test)], [min(y_test), max(y_test)], 'r--')
plt.xlabel("actual values")
plt.ylabel("predict values")
plt.title("random forest fitness")
plt.grid(True)
plt.tight_layout()
plt.savefig("fitting_plot.png", dpi=300)
plt.show()

# 9. 导出结果到Excel
result_df = pd.DataFrame({
    '真实值': y_test,
    '预测值': y_pred
})
result_df.to_excel("预测结果.xlsx", index=False)

# 导出模型评估指标
with open("模型性能.txt", "w", encoding='utf-8') as f:
    f.write(f"最优参数: {grid_search.best_params_}\n")
    f.write(f"测试集R²: {r2:.4f}\n")
    f.write(f"测试集MSE: {mse:.4f}\n")
    f.write(f"交叉验证R²均值: {np.mean(cv_scores):.4f}\n")
