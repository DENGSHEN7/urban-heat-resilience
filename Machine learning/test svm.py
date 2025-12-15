import pandas as pd
import numpy as np
from sklearn.svm import SVR
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
import joblib

# 1. 读取Excel数据
file_path = r'D:\科学研究\Study Ⅳ\paper\Data\Whole\DATA FOR REGRESSION.xlsx'  # 替换为你的文件路径
df = pd.read_excel(file_path)

# 2. 提取自变量和因变量
X = df.iloc[:, 4:8].values
y = df.iloc[:, 8].values.reshape(-1, 1)

# 3. 标准化
scaler_X = StandardScaler()
scaler_y = StandardScaler()

X_scaled = scaler_X.fit_transform(X)
y_scaled = scaler_y.fit_transform(y).ravel()

# 4. 训练/测试集划分
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y_scaled, test_size=0.2, random_state=42)

# 5. 定义超参数搜索空间
param_grid = {
    'C': [0.1, 1, 10, 100],
    'gamma': ['scale', 'auto', 0.001, 0.01, 0.1, 1],
    'kernel': ['rbf']  # 也可以尝试 ['linear', 'poly', 'rbf']
}

# 6. 网格搜索 + 交叉验证
grid_search = GridSearchCV(SVR(), param_grid, cv=5, scoring='r2', n_jobs=-1)
grid_search.fit(X_train, y_train)

# 7. 获取最优模型
best_model = grid_search.best_estimator_
print("最优参数组合：", grid_search.best_params_)
print("交叉验证最优得分：", grid_search.best_score_)

# 8. 使用最优模型预测
y_pred_scaled = best_model.predict(X_test)

# 9. 还原预测结果
y_test_orig = scaler_y.inverse_transform(y_test.reshape(-1, 1)).ravel()
y_pred_orig = scaler_y.inverse_transform(y_pred_scaled.reshape(-1, 1)).ravel()

# 10. 模型评估
mse = mean_squared_error(y_test_orig, y_pred_orig)
r2 = r2_score(y_test_orig, y_pred_orig)
print(f"测试集均方误差 (MSE): {mse:.4f}")
print(f"测试集决定系数 (R²): {r2:.4f}")

# 11. 保存模型和Scaler
joblib.dump(best_model, 'svm_best_model.pkl')
joblib.dump(scaler_X, 'scaler_X.pkl')
joblib.dump(scaler_y, 'scaler_y.pkl')

# 12. 导出预测结果
results = pd.DataFrame({
    '实际值': y_test_orig,
    '预测值': y_pred_orig
})
results.to_excel('svm_predictions_with_tuning.xlsx', index=False)

# 13. 可视化
plt.figure(figsize=(6, 6))
plt.scatter(y_test_orig, y_pred_orig, color='blue', label='predict vs actual')
plt.plot([min(y_test_orig), max(y_test_orig)], [min(y_test_orig), max(y_test_orig)], 'r--', label='Ideal fit line')

# # 写入性能指标文字
# plt.text(0.05, 0.95,
#          f'MSE = {mse:.4f}\nR² = {r2:.4f}',
#          transform=plt.gca().transAxes,
#          fontsize=12,
#          verticalalignment='top',
#          bbox=dict(boxstyle='round,pad=0.3', facecolor='lightyellow', edgecolor='gray'))

plt.xlabel('actual values')
plt.ylabel('predict values')
plt.title('SVM regression model fitness')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('svm_fit_plot.png')
plt.show()