
import pandas as pd
import shap
import joblib
import matplotlib.pyplot as plt

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Load processed training data
d = pd.read_csv(
    PROJECT_ROOT / 'data' / 'processed' / 'train_FD001_features.csv'
)

X = d.drop(columns=['RUL', 'engine_id'])

# Load NASA test features
columns = (
    ['engine_id', 'cycle']
    + [f'op_setting_{i}' for i in range(1, 4)]
    + [f'sensor_{i}' for i in range(1, 22)]
)

test = pd.read_csv(
    PROJECT_ROOT / 'data' / 'raw' / 'test_FD001.txt',
    sep=r'\s+',
    header=None
)

test.columns = columns
test = test.sort_values(
    ['engine_id', 'cycle']
).reset_index(drop=True)

sensor_cols = [f'sensor_{i}' for i in range(1, 22)]

for sensor in sensor_cols:
    test[f'{sensor}_rolling_mean'] = (
        test.groupby('engine_id')[sensor]
        .transform(lambda x: x.rolling(3).mean())
    )

    test[f'{sensor}_rolling_std'] = (
        test.groupby('engine_id')[sensor]
        .transform(lambda x: x.rolling(3).std())
    )

    test[f'{sensor}_trend'] = (
        test.groupby('engine_id')[sensor].diff()
    )

test = test.dropna()
test = test.groupby('engine_id').tail(1).reset_index(drop=True)

# Select Engine 18
engine = test[test['engine_id'] == 18]

feature_columns = X.columns.tolist()
engine_X = engine[feature_columns]

# Load capped Random Forest
model = joblib.load(
    PROJECT_ROOT / 'models' / 'random_forest_capped_fd001.pkl'
)

prediction = model.predict(engine_X)[0]

print("Engine ID: 18")
print("Predicted RUL:", round(prediction, 2))
print("Actual RUL: 28")

# Calculate SHAP values
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(engine_X)

# Display feature contributions
explanation = pd.DataFrame({
    'Feature': feature_columns,
    'SHAP_Value': shap_values[0],
    'Feature_Value': engine_X.iloc[0].values
})

explanation['Absolute_SHAP'] = explanation['SHAP_Value'].abs()

explanation = explanation.sort_values(
    'Absolute_SHAP',
    ascending=False
)

print("\nTOP 15 FEATURES INFLUENCING ENGINE 18")
print("-------------------------------------")
print(
    explanation[
        ['Feature', 'Feature_Value', 'SHAP_Value']
    ].head(15).to_string(index=False)
)

# Waterfall plot
shap_explanation = shap.Explanation(
    values=shap_values[0],
    base_values=explainer.expected_value,
    data=engine_X.iloc[0].values,
    feature_names=feature_columns
)

shap.plots.waterfall(
    shap_explanation,
    max_display=15,
    show=False
)

plt.tight_layout()

plt.savefig(
    PROJECT_ROOT / 'data' / 'processed' / 'engine_18_shap.png',
    dpi=300,
    bbox_inches='tight'
)

plt.show()

print("\nIndividual SHAP analysis saved!")
