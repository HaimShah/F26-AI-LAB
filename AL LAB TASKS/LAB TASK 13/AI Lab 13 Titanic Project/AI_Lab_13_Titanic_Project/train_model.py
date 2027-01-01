from pathlib import Path
import urllib.request
import joblib
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
DATA_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
DATA_FILE = DATA_DIR / "train.csv"
DATA_URL = "https://raw.githubusercontent.com/rebeccabilbro/titanic/master/data/train.csv"

if not DATA_FILE.exists():
    print("Downloading Titanic train.csv ...")
    urllib.request.urlretrieve(DATA_URL, DATA_FILE)

df = pd.read_csv(DATA_FILE)

# Task 1: dataset inspection
print("\\nHEAD\\n", df.head())
print("\\nTAIL\\n", df.tail())
print("\\nSHAPE:", df.shape)
print("\\nCOLUMNS:", list(df.columns))
print("\\nDATA TYPES\\n", df.dtypes)
print("\\nMISSING VALUES\\n", df.isnull().sum())
print("\\nDATASET SOURCE:", DATA_URL)

target = "Survived"
features = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"]
X = df[features]
y = df[target]

# Task 2: EDA
print("\\nTARGET DISTRIBUTION\\n", y.value_counts())
print("\\nTARGET PERCENTAGES\\n", y.value_counts(normalize=True) * 100)
print("\\nDUPLICATE ROWS:", df.duplicated().sum())
print("\\nSURVIVAL BY SEX\\n", df.groupby("Sex")[target].mean())
print("\\nSURVIVAL BY PASSENGER CLASS\\n", df.groupby("Pclass")[target].mean())

ax = y.value_counts().sort_index().plot(kind="bar", title="Titanic Survival Distribution",
                                        xlabel="Survived (0=No, 1=Yes)", ylabel="Passenger Count")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "target_distribution.png")
plt.close()

pd.crosstab(df["Sex"], y, normalize="index").plot(kind="bar", title="Survival Rate by Sex")
plt.ylabel("Proportion")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "survival_by_sex.png")
plt.close()

pd.crosstab(df["Pclass"], y, normalize="index").plot(kind="bar", title="Survival Rate by Passenger Class")
plt.ylabel("Proportion")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "survival_by_class.png")
plt.close()

numeric_features = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
categorical_features = ["Sex", "Embarked"]

numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])
categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])
preprocessor = ColumnTransformer([
    ("num", numeric_pipeline, numeric_features),
    ("cat", categorical_pipeline, categorical_features)
])

# Task 3: one stratified split shared by every model.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

models = {
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
    "Decision Tree": DecisionTreeClassifier(random_state=42, max_depth=5),
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42, max_depth=6),
    "SVM": SVC(kernel="rbf", C=1.0)
}

results = []
pipelines = {}
for name, estimator in models.items():
    pipe = Pipeline([("preprocessing", preprocessor), ("model", estimator)])
    pipe.fit(X_train, y_train)
    predictions = pipe.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    results.append({"Model": name, "Test Accuracy": round(accuracy, 4)})
    pipelines[name] = pipe
    print(f"\\n{name} accuracy: {accuracy:.4f}")
    print(classification_report(y_test, predictions, zero_division=0))
    if name == "Random Forest":
        print("Random Forest confusion matrix:\\n", confusion_matrix(y_test, predictions))

# Task 4: comparison and save best complete pipeline.
comparison = pd.DataFrame(results).sort_values("Test Accuracy", ascending=False)
print("\\nMODEL COMPARISON\\n", comparison.to_string(index=False))
comparison.to_csv(OUTPUT_DIR / "model_comparison.csv", index=False)

best_name = comparison.iloc[0]["Model"]
best_pipeline = pipelines[best_name]
joblib.dump(best_pipeline, ROOT / "best_model.joblib")
with open(OUTPUT_DIR / "best_model.txt", "w", encoding="utf-8") as f:
    f.write(f"Best model on this test split: {best_name}\\n")
    f.write(comparison.to_string(index=False))
print(f"\\nSaved best pipeline: {best_name} -> best_model.joblib")
print("Run the Flask app with: python app.py")
