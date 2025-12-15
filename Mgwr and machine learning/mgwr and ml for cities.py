import geopandas as gpd
import pandas as pd
import numpy as np
import os
from mgwr.gwr import GWR
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split, cross_val_score, KFold, GridSearchCV
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import matplotlib.pyplot as plt
import seaborn as sns
import shap
from alepython import ale_plot

# 设置 matplotlib 字体
plt.rcParams['font.family'] = 'Arial'

# ========== 路径设置 ==========
shp_path = r"E:\Heat Resilience Dataset DLR self\WUXI CITY\DATA_WUXI_SHP\DATAWUXI2010.shp"
output_folder = r"D:\Python Learning\Mgwr and machine learning\output_results\WUXI\every year\2010"
target_var = "HRI"
independent_vars = ["LUM", "BUD", "GC", "WC", "ABH"]
os.makedirs(output_folder, exist_ok=True)

# ========== 数据读取与准备 ==========
gdf = gpd.read_file(shp_path)
coords = np.array([[geom.centroid.x, geom.centroid.y] for geom in gdf.geometry])
X = gdf[independent_vars].values
y = gdf[[target_var]].values

# ========== GWR 模型 ==========
manual_bw = 300
gwr_model = GWR(coords, y, X, bw=manual_bw, fixed=False, kernel='bisquare').fit()
coeffs_df = pd.DataFrame(gwr_model.params, columns=["Intercept"] + [f"{var}_gwr" for var in independent_vars])
gdf = pd.concat([gdf, coeffs_df[[f"{var}_gwr" for var in independent_vars]]], axis=1)

# 保存 GWR 系数
gwr_coeffs_path = os.path.join(output_folder, "GWR_coefficients.csv")
coeffs_df.to_csv(gwr_coeffs_path, index=False)

# ========== GWR 系数地图 ==========
gwr_map_folder = os.path.join(output_folder, "gwr_maps")
os.makedirs(gwr_map_folder, exist_ok=True)

for var in independent_vars:
    column_name = f"{var}_gwr"
    plt.figure(figsize=(6, 6))
    gdf.plot(column=column_name, cmap='coolwarm', legend=True,
             legend_kwds={'label': f"{var} GWR Coefficient", 'shrink': 0.6})
    plt.title(f"GWR Coefficient Map: {var}")
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(os.path.join(gwr_map_folder, f"{var}_gwr_map.png"))
    plt.close()

# ========== 构建机器学习数据集 ==========
X_all_df = gdf[independent_vars + [f"{var}_gwr" for var in independent_vars]]
y_all = gdf[target_var]
X_train, X_test, y_train, y_test = train_test_split(X_all_df, y_all, test_size=0.3, random_state=42)

# ========== XGBoost 网格调参 ==========
param_grid = {
    'n_estimators': [50, 100, 200],
    'max_depth': [3, 5, 7],
    'learning_rate': [0.01, 0.05, 0.1],
    'subsample': [0.8, 0.9, 1.0],
    'colsample_bytree': [0.8, 0.9, 1.0],
    'reg_alpha': [0, 0.1, 1],
    'reg_lambda': [0, 0.1, 1]
}
model = XGBRegressor()
grid_search = GridSearchCV(model, param_grid, cv=5, n_jobs=-1, verbose=1, scoring='r2')
grid_search.fit(X_train, y_train)
best_model = grid_search.best_estimator_
print("✅ 最佳参数：", grid_search.best_params_)
print("✅ 最佳 R2 分数：", grid_search.best_score_)

# ========== 评估与图表 ==========
def evaluate_and_plot(model, X_train, X_test, y_train, y_test, model_name, output_folder):
    def plot_and_save_results(X, y_true, label, suffix):
        y_pred = model.predict(X)
        residuals = y_true - y_pred
        metrics = {
            "R2": r2_score(y_true, y_pred),
            "RMSE": mean_squared_error(y_true, y_pred, squared=False),
            "MAE": mean_absolute_error(y_true, y_pred)
        }
        pd.DataFrame([metrics]).to_csv(os.path.join(output_folder, f"{model_name}_{suffix}_metrics.csv"), index=False)

        plt.figure(figsize=(6, 6))
        sns.scatterplot(x=y_true, y=residuals)
        plt.axhline(0, color='red', linestyle='--')
        plt.xlabel("True Values")
        plt.ylabel("Residuals")
        plt.title(f"{model_name} - Residual Plot ({label})")
        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, f"{model_name}_{suffix}_residuals.png"))
        plt.close()

        plt.figure(figsize=(6, 6))
        sns.scatterplot(x=y_true, y=y_pred)
        plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], color='red', linestyle='--')
        plt.xlabel("True Values")
        plt.ylabel("Predicted Values")
        plt.title(f"{model_name} - Prediction Plot ({label})")
        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, f"{model_name}_{suffix}_pred_vs_true.png"))
        plt.close()

        plt.figure(figsize=(6, 6))
        sns.histplot(residuals, kde=True)
        plt.title(f"{model_name} - Prediction Error Distribution ({label})")
        plt.xlabel("Residuals")
        plt.tight_layout()
        plt.savefig(os.path.join(output_folder, f"{model_name}_{suffix}_error_dist.png"))
        plt.close()

        pd.DataFrame({"y_true": y_true.values, "y_pred": y_pred}).to_csv(
            os.path.join(output_folder, f"{model_name}_{suffix}_predictions.csv"), index=False)

    plot_and_save_results(X_test, y_test, label="Test Set", suffix="test")
    plot_and_save_results(X_train, y_train, label="Train Set", suffix="train")

    kf = KFold(n_splits=10, shuffle=True, random_state=42)
    X_all_cv = pd.concat([X_train, X_test], axis=0)
    y_all_cv = pd.concat([y_train, y_test], axis=0)
    cv_r2 = cross_val_score(model, X_all_cv, y_all_cv, cv=kf, scoring='r2')
    cv_rmse = np.sqrt(-cross_val_score(model, X_all_cv, y_all_cv, cv=kf, scoring='neg_mean_squared_error'))
    pd.DataFrame({
        "CV_R2_mean": [cv_r2.mean()],
        "CV_R2_std": [cv_r2.std()],
        "CV_RMSE_mean": [cv_rmse.mean()],
        "CV_RMSE_std": [cv_rmse.std()]
    }).to_csv(os.path.join(output_folder, f"{model_name}_cv_scores.csv"), index=False)

evaluate_and_plot(best_model, X_train, X_test, y_train, y_test, "GWR_XGB_Optimized", output_folder)

# ========== SHAP 分析 ==========
shap_folder = os.path.join(output_folder, "shap_results")
os.makedirs(shap_folder, exist_ok=True)
explainer = shap.Explainer(best_model)
shap_values = explainer(X_all_df)

plt.figure()
shap.summary_plot(shap_values, X_all_df, show=False, plot_type="bar")
plt.tight_layout()
plt.savefig(os.path.join(shap_folder, "shap_summary_bar.png"))
plt.close()

plt.figure()
shap.summary_plot(shap_values, X_all_df, show=False)
plt.tight_layout()
plt.savefig(os.path.join(shap_folder, "shap_summary_scatter.png"))
plt.close()

for var in X_all_df.columns:
    plt.figure()
    shap.dependence_plot(var, shap_values.values, X_all_df, show=False)
    plt.tight_layout()
    plt.savefig(os.path.join(shap_folder, f"shap_dependence_{var}.png"))
    plt.close()

shap_df = pd.DataFrame(shap_values.values, columns=X_all_df.columns)
shap_df.to_csv(os.path.join(shap_folder, "shap_values.csv"), index=False)

# ========== 包含因变量的变量相关性热力图 ==========
corr_folder = os.path.join(output_folder, "correlation")
os.makedirs(corr_folder, exist_ok=True)

# 合并 X 和 y 生成新的 DataFrame
Xy_df = X_all_df.copy()
Xy_df[target_var] = y_all.values

# 计算皮尔逊相关系数矩阵
corr_matrix = Xy_df.corr(method='pearson')

# 保存为 CSV
corr_matrix.to_csv(os.path.join(corr_folder, "correlation_matrix_with_target.csv"))

# 画热力图
plt.figure(figsize=(10, 10))
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", square=True,
            cbar_kws={"shrink": 0.8}, linewidths=0.5, linecolor='gray')
plt.title("Feature Correlation Heatmap (including target)")
plt.tight_layout()
plt.savefig(os.path.join(corr_folder, "correlation_heatmap_with_target.png"))
plt.close()

# ========== ALE 分析（alepython） ==========有问题，先不做这部分了
# ale_folder = os.path.join(output_folder, "ale_results")
# os.makedirs(ale_folder, exist_ok=True)
#
# for var in X_all_df.columns:
#     try:
#         fig, ax = plt.subplots(figsize=(6, 6))
#         ale_plot(model=best_model, train_set=X_all_df, feature_name=var, ax=ax, bins=20, monte_carlo=False)
#         ax.set_title(f"ALE Plot: {var}")
#         plt.tight_layout()
#         plt.savefig(os.path.join(ale_folder, f"ale_{var}.png"))
#         plt.close(fig)  # 释放资源
#     except Exception as e:
#         print(f"❌ ALE 绘图失败：{var}，错误信息：{e}")

print("✅ 所有分析与图表已完成并保存！")