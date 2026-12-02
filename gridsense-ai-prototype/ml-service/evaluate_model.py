import json
import os
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, accuracy_score, f1_score, classification_report

def risk_to_category(scores):

    categories = []
    for s in scores:
        if s >= 0.80:
            categories.append("CRITICAL")
        elif s >= 0.65:
            categories.append("HIGH")
        elif s >= 0.35:
            categories.append("MODERATE")
        else:
            categories.append("LOW")
    return np.array(categories)

def generate_synthetic_dataset(n_samples=1000, seed=42):

    np.random.seed(seed)

    freq_dev = np.random.exponential(scale=0.04, size=n_samples)
    volt_dev = np.random.exponential(scale=0.025, size=n_samples)
    penetration = np.random.uniform(0.1, 1.2, size=n_samples)
    ramp_stress = np.random.uniform(0.0, 0.8, size=n_samples)
    overgen = np.maximum(0.0, penetration - 0.9) * 0.5
    reactive_stress = np.random.uniform(0.0, 0.4, size=n_samples)
    load_var = np.random.uniform(0.0, 0.5, size=n_samples)

    X = np.column_stack([
        freq_dev,
        volt_dev,
        penetration,
        ramp_stress,
        overgen,
        reactive_stress,
        load_var
    ])

    y = (
        0.10 +
        freq_dev * 4.2 +
        volt_dev * 3.5 +
        np.maximum(0.0, penetration - 0.7) * 0.45 +
        ramp_stress * 0.35 +
        overgen * 0.5 +
        reactive_stress * 0.2
    )

    y = np.clip(y + np.random.normal(0, 0.02, size=n_samples), 0.05, 0.98)

    return X, y

def run_evaluation():
    print("Generating synthetic dataset (1,000 samples, seed=42)...")
    X, y = generate_synthetic_dataset(n_samples=1000, seed=42)

    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y, test_size=0.15, random_state=42
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val, test_size=(15/85), random_state=42
    )

    print(f"Dataset split: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}")

    dummy = DummyRegressor(strategy="mean")
    dummy.fit(X_train, y_train)
    dummy_pred = dummy.predict(X_test)
    dummy_mae = float(mean_absolute_error(y_test, dummy_pred))
    dummy_rmse = float(root_mean_squared_error(y_test, dummy_pred))

    lr = LinearRegression()
    lr.fit(X_train, y_train)
    lr_pred = lr.predict(X_test)
    lr_mae = float(mean_absolute_error(y_test, lr_pred))
    lr_rmse = float(root_mean_squared_error(y_test, lr_pred))

    rf = RandomForestRegressor(n_estimators=50, max_depth=6, random_state=42)
    rf.fit(X_train, y_train)

    val_pred = rf.predict(X_val)
    val_mae = float(mean_absolute_error(y_val, val_pred))
    val_rmse = float(root_mean_squared_error(y_val, val_pred))

    test_pred = rf.predict(X_test)
    test_mae = float(mean_absolute_error(y_test, test_pred))
    test_rmse = float(root_mean_squared_error(y_test, test_pred))

    y_test_cats = risk_to_category(y_test)
    rf_test_cats = risk_to_category(test_pred)
    dummy_test_cats = risk_to_category(dummy_pred)
    lr_test_cats = risk_to_category(lr_pred)

    rf_acc = float(accuracy_score(y_test_cats, rf_test_cats))
    rf_f1_macro = float(f1_score(y_test_cats, rf_test_cats, average="macro", zero_division=0))
    dummy_acc = float(accuracy_score(y_test_cats, dummy_test_cats))
    lr_acc = float(accuracy_score(y_test_cats, lr_test_cats))

    report = classification_report(y_test_cats, rf_test_cats, output_dict=True, zero_division=0)

    results = {
        "evaluation_disclaimer": "SYNTHETIC PIPELINE BENCHMARK: Evaluates machine learning algorithms against synthetic generator formulations. Not real grid validation.",
        "dataset": {
            "n_samples": 1000,
            "train_size": len(X_train),
            "val_size": len(X_val),
            "test_size": len(X_test),
            "seed": 42
        },
        "regression_metrics": {
            "mean_predictor_baseline": {
                "test_mae": round(dummy_mae, 4),
                "test_rmse": round(dummy_rmse, 4),
                "category_accuracy": round(dummy_acc, 4)
            },
            "linear_regression_baseline": {
                "test_mae": round(lr_mae, 4),
                "test_rmse": round(lr_rmse, 4),
                "category_accuracy": round(lr_acc, 4)
            },
            "random_forest_prototype": {
                "val_mae": round(val_mae, 4),
                "val_rmse": round(val_rmse, 4),
                "test_mae": round(test_mae, 4),
                "test_rmse": round(test_rmse, 4),
                "category_accuracy": round(rf_acc, 4),
                "category_macro_f1": round(rf_f1_macro, 4)
            }
        },
        "classification_breakdown": {
            cat: {
                "precision": round(report[cat]["precision"], 4),
                "recall": round(report[cat]["recall"], 4),
                "f1_score": round(report[cat]["f1-score"], 4),
                "support": report[cat]["support"]
            }
            for cat in ["LOW", "MODERATE", "HIGH", "CRITICAL"] if cat in report
        }
    }

    out_path = os.path.join(os.path.dirname(__file__), "evaluation_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nEvaluation completed. Results saved to: {out_path}")
    print("\n--- RESULTS SUMMARY ---")
    print(f"Mean Predictor Baseline MAE:     {dummy_mae:.4f} | RMSE: {dummy_rmse:.4f} | Acc: {dummy_acc*100:.1f}%")
    print(f"Linear Regression Baseline MAE: {lr_mae:.4f} | RMSE: {lr_rmse:.4f} | Acc: {lr_acc*100:.1f}%")
    print(f"Random Forest Prototype MAE:     {test_mae:.4f} | RMSE: {test_rmse:.4f} | Acc: {rf_acc*100:.1f}% (F1-macro: {rf_f1_macro:.4f})")

    return results

if __name__ == "__main__":
    run_evaluation()
