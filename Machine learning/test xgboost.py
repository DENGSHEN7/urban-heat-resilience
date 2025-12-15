import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import shap

from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
from sklearn.linear_model import LinearRegression, Lasso
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor

# 设置输出文件夹
output_dir = r"D:\科研项目\科研项目\04 Study Ⅳ-城市热韧性-干子刊\paper\Data\Whole\data figures\xgboost\7.1"
os.makedirs(output_dir, exist_ok=True)

# 忽略字体与除零警告
warnings.filterwarnings("ignore")

# 设置字体为Arial
plt.rcParams["font.family"] = "Arial"
sns.set(font="Arial")

# 读取数据
file_path = r'D:\科研项目\科研项目\04 Study Ⅳ-城市热韧性-干子刊\paper\Data\Whole\DATA FOR REGRESSION LG.xlsx'
df = pd.read_excel(file_path)

# 数据清洗：选第3到第9列（含6个自变量 + 1个因变量），清除空值和0
df_clean = df.iloc[:, 2:9].replace(0, np.nan).dropna()

# 自变量和因变量
X = df_clean.iloc[:, 0:6]  # 第3到第8列
y = df_clean.iloc[:, 6]    # 第9列

# 特征名
feature_names = X.columns.tolist()

# 数据标准化
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# 划分训练测试集
X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)

# XGBoost 模型训练与调参
xgb = XGBRegressor(objective="reg:squarederror", random_state=42)
param_grid = {
    'max_depth': [3],
    'n_estimators': [100],
    'learning_rate': [0.1]
}
cv_model = GridSearchCV(xgb, param_grid, cv=5)
cv_model.fit(X_train, y_train)
best_model = cv_model.best_estimator_

# 模型预测
y_pred = best_model.predict(X_test)

# 拟合图
plt.figure(figsize=(6, 6))
plt.scatter(y_test, y_pred, alpha=0.6)
plt.plot([y.min(), y.max()], [y.min(), y.max()], 'r--')
plt.xlabel("Observed", fontsize=12)
plt.ylabel("Predicted", fontsize=12)
r2 = r2_score(y_test, y_pred)
plt.text(0.05, 0.95, f"R² = {r2:.4f}", transform=plt.gca().transAxes, fontsize=12, verticalalignment='top')
plt.title("XGBoost Observed vs. Predicted", fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "xgboost_fit.png"), dpi=300)

# 模型评估
mse = mean_squared_error(y_test, y_pred)
cv_r2 = cross_val_score(best_model, X_scaled, y, cv=5, scoring='r2').mean()
print(f"XGBoost: R² = {r2:.4f}, MSE = {mse:.4f}, CV R² = {cv_r2:.4f}")

# SHAP 可解释性分析
explainer = shap.Explainer(best_model)
shap_values = explainer(X_train)

# SHAP Summary Plot
plt.figure(figsize=(10, 10))
shap.summary_plot(shap_values, X_train, feature_names=feature_names, show=False)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "shap_summary.png"), dpi=300)
plt.close()

# SHAP 依赖图
for i in range(X_train.shape[1]):
    shap.dependence_plot(i, shap_values.values, X_train, feature_names=feature_names, show=False)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f"shap_dependence_{feature_names[i]}.png"), dpi=300)
    plt.close()

# 模型残差分析图
residuals = y_test - y_pred
plt.figure(figsize=(6, 6))
plt.scatter(y_pred, residuals, alpha=0.6)
plt.axhline(0, color='red', linestyle='--')
plt.xlabel("Predicted")
plt.ylabel("Residual")
plt.title("Residuals Plot - XGBoost")
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "xgboost_residuals.png"), dpi=300)
plt.close()

# 多模型比较
models = {
    "XGBoost": best_model,
    "RandomForest": RandomForestRegressor(random_state=42),
    "SVR": SVR(),
    "LinearRegression": LinearRegression(),
    "Lasso": Lasso(random_state=42),
    "LightGBM": LGBMRegressor(random_state=42)
}

results = []
for name, model in models.items():
    model.fit(X_train, y_train)

    # 先对训练集和测试集都做预测
    train_pred = model.predict(X_train)
    test_pred = model.predict(X_test)

    # 计算评估指标
    r2 = r2_score(y_test, test_pred)
    mse = mean_squared_error(y_test, test_pred)
    cv_r2 = cross_val_score(model, X_scaled, y, cv=5, scoring='r2').mean()
    results.append([name, r2, mse, cv_r2])

    # 保存训练集预测结果
    df_train_pred = pd.DataFrame({
        "y_true": y_train.values,
        "y_pred": train_pred
    })
    df_train_pred.to_excel(os.path.join(output_dir, f"{name.lower()}_train_predictions.xlsx"), index=False)

    # 保存测试集预测结果
    df_test_pred = pd.DataFrame({
        "y_true": y_test.values,
        "y_pred": test_pred
    })
    df_test_pred.to_excel(os.path.join(output_dir, f"{name.lower()}_test_predictions.xlsx"), index=False)

    # 拟合散点图（Observed vs. Predicted）
    plt.figure(figsize=(6, 6))
    plt.scatter(y_test, test_pred, alpha=0.6)
    plt.plot([y.min(), y.max()], [y.min(), y.max()], 'r--')
    plt.xlabel("Observed", fontsize=12)
    plt.ylabel("Predicted", fontsize=12)
    plt.title(f"{name} Observed vs. Predicted", fontsize=14)
    plt.text(0.05, 0.95, f"R² = {r2:.4f}", transform=plt.gca().transAxes,
             fontsize=12, verticalalignment='top')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f"{name.lower()}_fit.png"), dpi=300)
    plt.close()

result_df = pd.DataFrame(results, columns=["Model", "R2", "MSE", "CV_R2"])
result_df.to_excel(os.path.join(output_dir, "model_comparison.xlsx"), index=False)
print("\n📊 模型评估指标：")
print(result_df)

# 多模型性能比较图
plt.figure(figsize=(10, 5))
for metric in ["R2", "CV_R2"]:
    plt.plot(result_df["Model"], result_df[metric], marker='o', label=metric)
plt.ylabel("Score")
plt.title("Model Comparison")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "model_comparison_plot.png"), dpi=300)
plt.close()

# 相关性矩阵图
sns.set(style="whitegrid")

# 散点矩阵 + 拟合线 + 置信区间
g = sns.pairplot(df_clean, kind="reg", plot_kws={"line_kws":{'color':'red'}, "scatter_kws": {"alpha": 0.6}}, diag_kind="kde")
g.fig.suptitle("Scatter Matrix with Fit Lines", fontsize=14)
g.fig.tight_layout()
g.savefig(os.path.join(output_dir, "correlation_matrix_scatter.png"), dpi=300)
plt.close()

# 热图
corr = df_clean.corr()
plt.figure(figsize=(6, 6))
sns.heatmap(corr, annot=True, cmap="RdBu_r", center=0, square=True, fmt=".2f")
plt.title("Correlation Heatmap", fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "correlation_heatmap.png"), dpi=300)
plt.close()

print("✅ 分析完成，所有图表和表格已保存至 output 文件夹。")