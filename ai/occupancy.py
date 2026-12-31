
import sqlite3
import pandas as pd

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "smart_home.db"


def load_data():

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM sensor_readings",
        conn
    )

    conn.close()

    return df


def train_model():

    df = load_data()

    if len(df) < 30:
        print("Not enough readings! Collect at least 30 readings.")
        return

    # Create demonstration labels using simulated sensor rules.
    df["occupied"] = (
        (df["motion"] == 1) |
        (df["sound"] > 40)
    ).astype(int)

    features = ["temperature", "motion", "light", "sound"]

    X = df[features]
    y = df["occupied"]

    if y.nunique() < 2:
        print("Need examples of both occupied and unoccupied states.")
        return

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    model = make_pipeline(
        SimpleImputer(strategy="median"),
        RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight="balanced"
        )
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\nMODEL TRAINED SUCCESSFULLY!")
    print("Accuracy:", round(accuracy_score(y_test, predictions) * 100, 2), "%")
    print("\nClassification Report:")
    print(classification_report(y_test, predictions, zero_division=0))

    return model


if __name__ == "__main__":
    train_model()
