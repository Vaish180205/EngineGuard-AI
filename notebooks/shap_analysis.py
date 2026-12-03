
import pandas as pd
import numpy as np
import joblib
import shap
import matplotlib.pyplot as plt

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed training data
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

# Prepare features
X = d.drop(columns=['RUL', 'engine_id'])

# Load capped Random Forest
model = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_capped_fd001.pkl'
)

# Use a sample for faster SHAP computation
X_sample = X.sample(
    n=min(500, len(X)),
    random_state=42
)

print("Calculating SHAP values...")

# Create SHAP explainer
explainer = shap.TreeExplainer(model)

shap_values = explainer.shap_values(X_sample)

print("SHAP calculation completed!")

# Global feature importance
importance = pd.DataFrame({
    'Feature': X_sample.columns,
    'Mean_Absolute_SHAP': np.abs(shap_values).mean(axis=0)
})

importance = importance.sort_values(
    by='Mean_Absolute_SHAP',
    ascending=False
)

print("\nTOP 15 FEATURES BY SHAP IMPORTANCE")
print("----------------------------------")
print(importance.head(15).to_string(index=False))

# SHAP summary plot
plt.figure()
shap.summary_plot(
    shap_values,
    X_sample,
    show=False,
    max_display=15
)

plt.tight_layout()
plt.savefig(
    PROJECT_ROOT / 'data' / 'processed' / 'shap_summary.png',
    dpi=300,
    bbox_inches='tight'
)

plt.show()

print("\nSHAP summary saved successfully!")
