import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

data = pd.read_csv("ML/attendance_dataset.csv")

X = data[
    [
        "attendance_days",
        "absent_days",
        "avg_hours"
    ]
]

y = data["label"]

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X, y)

pickle.dump(
    model,
    open("attendance_model.pkl", "wb")
)

print("Model Trained Successfully")