from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from models import db, User, Prediction
import joblib
import numpy as np

app = Flask(__name__)

app.config["SECRET_KEY"] = "heart_prediction_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///heart.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

bcrypt = Bcrypt(app)

login_manager = LoginManager()

login_manager.login_view = "login"

login_manager.init_app(app)

model = joblib.load("model.pkl")
scaler = joblib.load("scaler.pkl")


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()


@app.route("/")
def index():
    return redirect(url_for("login"))


# ==========================
# Register
# ==========================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]

        email = request.form["email"]

        password = request.form["password"]

        confirm = request.form["confirm_password"]

        if password != confirm:

            flash("Passwords do not match")

            return redirect(url_for("register"))

        user = User.query.filter_by(email=email).first()

        if user:

            flash("Email already exists")

            return redirect(url_for("register"))

        hashed = bcrypt.generate_password_hash(password).decode("utf-8")

        new_user = User(
            name=name,
            email=email,
            password=hashed
        )

        db.session.add(new_user)

        db.session.commit()

        flash("Registration Successful")

        return redirect(url_for("login"))

    return render_template("register.html")


# ==========================
# Login
# ==========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):

            login_user(user)

            flash("Login Successful")

            return redirect(url_for("dashboard"))

        flash("Invalid Email or Password")

    return render_template("login.html")


# ==========================
# Dashboard
# ==========================

@app.route("/dashboard")
@login_required
def dashboard():

    total = Prediction.query.filter_by(
        user_id=current_user.id
    ).count()

    high = Prediction.query.filter_by(
        user_id=current_user.id,
        prediction="High Risk"
    ).count()

    low = Prediction.query.filter_by(
        user_id=current_user.id,
        prediction="Low Risk"
    ).count()

    return render_template(
        "dashboard.html",
        total=total,
        high=high,
        low=low
    )
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import (
    LoginManager,
    login_user,
    login_required,
    logout_user,
    current_user
)
from flask_bcrypt import Bcrypt
from models import db, User, Prediction
import joblib
import numpy as np

app = Flask(__name__)

# -----------------------------
# Flask Configuration
# -----------------------------

app.config["SECRET_KEY"] = "heart_prediction_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///heart.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

bcrypt = Bcrypt(app)

login_manager = LoginManager()

login_manager.login_view = "login"

login_manager.init_app(app)

# -----------------------------
# Load ML Model
# -----------------------------

model = joblib.load("model.pkl")

scaler = joblib.load("scaler.pkl")

# -----------------------------
# User Loader
# -----------------------------

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# -----------------------------
# Create Database
# -----------------------------

with app.app_context():
    db.create_all()

# -----------------------------
# Home
# -----------------------------

@app.route("/")
def index():
    return render_template("index.html")

# -----------------------------
# Register
# -----------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        name = request.form["name"]

        email = request.form["email"]

        password = request.form["password"]

        confirm = request.form["confirm_password"]

        if password != confirm:

            flash("Passwords do not match", "danger")

            return redirect(url_for("register"))

        existing = User.query.filter_by(email=email).first()

        if existing:

            flash("Email already exists", "warning")

            return redirect(url_for("register"))

        hashed = bcrypt.generate_password_hash(password).decode("utf-8")

        user = User(
            name=name,
            email=email,
            password=hashed
        )

        db.session.add(user)

        db.session.commit()

        flash("Registration Successful", "success")

        return redirect(url_for("login"))

    return render_template("register.html")

# -----------------------------
# Login
# -----------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and bcrypt.check_password_hash(user.password, password):

            login_user(user)

            flash("Login Successful", "success")

            return redirect(url_for("dashboard"))

        flash("Invalid Email or Password", "danger")

    return render_template("login.html")

# -----------------------------
# Dashboard
# -----------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    total = Prediction.query.filter_by(
        user_id=current_user.id
    ).count()

    high = Prediction.query.filter_by(
        user_id=current_user.id,
        prediction="High Risk"
    ).count()

    low = Prediction.query.filter_by(
        user_id=current_user.id,
        prediction="Low Risk"
    ).count()

    return render_template(
        "dashboard.html",
        total=total,
        high=high,
        low=low
    )
# -----------------------------
# Prediction Page
# -----------------------------

@app.route("/predict", methods=["GET"])
@login_required
def predict_page():
    return render_template("predict.html")


# -----------------------------
# Predict Heart Disease
# -----------------------------

@app.route("/predict", methods=["POST"])
@login_required
def predict():

    try:

        age = float(request.form["age"])
        sex = float(request.form["sex"])
        cp = float(request.form["cp"])
        trestbps = float(request.form["trestbps"])
        chol = float(request.form["chol"])
        fbs = float(request.form["fbs"])
        restecg = float(request.form["restecg"])
        thalach = float(request.form["thalach"])
        exang = float(request.form["exang"])
        oldpeak = float(request.form["oldpeak"])
        slope = float(request.form["slope"])
        ca = float(request.form["ca"])
        thal = float(request.form["thal"])

        data = np.array([[
            age,
            sex,
            cp,
            trestbps,
            chol,
            fbs,
            restecg,
            thalach,
            exang,
            oldpeak,
            slope,
            ca,
            thal
        ]])

        data = scaler.transform(data)

        prediction = model.predict(data)[0]

        confidence = 0

        if hasattr(model, "predict_proba"):
            confidence = round(
                max(model.predict_proba(data)[0]) * 100,
                2
            )

        if prediction == 1:
            result = "High Risk"
        else:
            result = "Low Risk"

        new_prediction = Prediction(
            user_id=current_user.id,
            age=int(age),
            sex=int(sex),
            cp=int(cp),
            trestbps=int(trestbps),
            chol=int(chol),
            fbs=int(fbs),
            restecg=int(restecg),
            thalach=int(thalach),
            exang=int(exang),
            oldpeak=float(oldpeak),
            slope=int(slope),
            ca=int(ca),
            thal=int(thal),
            prediction=result,
            confidence=confidence
        )

        db.session.add(new_prediction)
        db.session.commit()

        return render_template(
            "result.html",
            prediction=result,
            confidence=confidence
        )

    except Exception as e:

        flash(str(e), "danger")

        return redirect(url_for("predict_page"))
    
# -----------------------------
# Prediction History
# -----------------------------

@app.route("/history")
@login_required
def history():

    predictions = Prediction.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Prediction.created_at.desc()
    ).all()

    return render_template(
        "history.html",
        predictions=predictions
    )


# -----------------------------
# Delete Prediction
# -----------------------------

@app.route("/delete/<int:id>")
@login_required
def delete_prediction(id):

    prediction = Prediction.query.get_or_404(id)

    if prediction.user_id != current_user.id:

        flash("Unauthorized Access", "danger")

        return redirect(url_for("history"))

    db.session.delete(prediction)

    db.session.commit()

    flash("Prediction Deleted Successfully", "success")

    return redirect(url_for("history"))


# -----------------------------
# Logout
# -----------------------------

@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Logged Out Successfully", "success")

    return redirect(url_for("login"))


# -----------------------------
# Run Flask App
# -----------------------------

if __name__ == "__main__":

    app.run(debug=True)