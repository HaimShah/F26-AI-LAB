from pathlib import Path
import joblib
import pandas as pd
from flask import Flask, render_template, request

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "best_model.joblib"
app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None
    error = None
    if request.method == "POST":
        try:
            pclass = int(request.form["Pclass"])
            sex = request.form["Sex"]
            age = float(request.form["Age"])
            sibsp = int(request.form["SibSp"])
            parch = int(request.form["Parch"])
            fare = float(request.form["Fare"])
            embarked = request.form["Embarked"]

            if pclass not in [1, 2, 3]:
                raise ValueError("Passenger class must be 1, 2, or 3.")
            if sex not in ["male", "female"]:
                raise ValueError("Please select a valid sex.")
            if not 0 <= age <= 100:
                raise ValueError("Age must be between 0 and 100.")
            if sibsp < 0 or parch < 0 or fare < 0:
                raise ValueError("Family counts and fare cannot be negative.")
            if embarked not in ["S", "C", "Q"]:
                raise ValueError("Embarked must be S, C, or Q.")

            passenger = pd.DataFrame([{
                "Pclass": pclass, "Sex": sex, "Age": age,
                "SibSp": sibsp, "Parch": parch, "Fare": fare,
                "Embarked": embarked
            }])
            model = joblib.load(MODEL_PATH)
            result = int(model.predict(passenger)[0])
            prediction = "Survived (1)" if result == 1 else "Did not survive (0)"
        except (ValueError, KeyError) as exc:
            error = f"Invalid input: {exc}"
        except FileNotFoundError:
            error = "Model file not found. First run: python train_model.py"

    return render_template("index.html", prediction=prediction, error=error)

if __name__ == "__main__":
    if not MODEL_PATH.exists():
        print("Please run 'python train_model.py' first.")
    else:
        app.run(debug=True)
