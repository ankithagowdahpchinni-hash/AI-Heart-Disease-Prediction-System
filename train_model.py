# ==========================================
# Heart Disease Prediction Model Training
# ==========================================

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

from sklearn.metrics import accuracy_score

# ==========================================
# Load Dataset
# ==========================================

print("=" * 50)
print("Loading Dataset...")
print("=" * 50)

df = pd.read_csv("heart.csv")

print("\nFirst 5 Rows:")
print(df.head())

print("\nDataset Shape:")
print(df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum())

# ==========================================
# Feature & Target
# ==========================================

X = df.drop("target", axis=1)
y = df["target"]

# ==========================================
# Split Dataset
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# ==========================================
# Feature Scaling
# ==========================================

scaler = StandardScaler()

X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Save scaler
joblib.dump(scaler, "scaler.pkl")

print("\nScaler Saved Successfully!")

# ==========================================
# Machine Learning Models
# ==========================================

models = {

    "Logistic Regression": LogisticRegression(max_iter=1000),

    "Decision Tree": DecisionTreeClassifier(random_state=42),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42
    ),

    "KNN": KNeighborsClassifier(n_neighbors=5),

    "SVM": SVC(probability=True)

}

best_model = None
best_accuracy = 0
best_model_name = ""

print("\nTraining Models...\n")

for name, model in models.items():

    model.fit(X_train, y_train)

    prediction = model.predict(X_test)

    accuracy = accuracy_score(y_test, prediction)

    print(f"{name:<25} Accuracy : {accuracy:.4f}")

    if accuracy > best_accuracy:

        best_accuracy = accuracy
        best_model = model
        best_model_name = name

# ==========================================
# Save Best Model
# ==========================================

joblib.dump(best_model, "model.pkl")

print("\n" + "=" * 50)
print("Training Completed Successfully")
print("=" * 50)

print(f"\nBest Model    : {best_model_name}")
print(f"Best Accuracy : {best_accuracy:.4f}")

print("\nSaved Files:")
print("✔ model.pkl")
print("✔ scaler.pkl")

print("\nProject Ready!")