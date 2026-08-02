print("Starting app...")
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy

import pickle
from sklearn.feature_extraction.text import CountVectorizer
app = Flask(__name__)
app.secret_key = "scamshield_secret_key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///scamshield.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

print("Step 1")
db = SQLAlchemy(app)
print("Loading model...")
model = pickle.load(open("model.pkl", "rb"))
print("Model loaded!")

print("Loading vectorizer...")
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))
print("Vectorizer loaded!")
print("Step 2")
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100))
    email = db.Column(db.String(100))
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))
class ScanHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.Text)
    result = db.Column(db.String(50))
    confidence = db.Column(db.Float)
    date = db.Column(db.DateTime, default=db.func.now())

@app.route("/", methods=["GET", "POST"])
def home():
    result = ""
    confidence = ""

    if request.method == "POST":
        message = request.form["message"]

        message_vector = vectorizer.transform([message])
        prediction = model.predict(message_vector)[0]

        probability = model.predict_proba(message_vector)[0]
        confidence = round(max(probability) * 100, 2)

        if prediction == "spam":
            result = "🚨 Scam Detected!"
        else:
            result = "✅ Safe Message"

    return render_template(
        "index.html",
        result=result,
        confidence=confidence
    )
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(
            username=username,
            password=password
        ).first()

        if user:
            session["user"] = user.username
            total_users = User.query.count()
            total_scans = ScanHistory.query.count()
            scam_count = ScanHistory.query.filter(
                ScanHistory.result == "🚨 Scam Detected!"
            ).count()
            safe_count = ScanHistory.query.filter(
                ScanHistory.result == "✅ Safe Message"
            ).count()

            return render_template(
                "dashboard.html",
                name=user.fullname,
                total_users=total_users,
                total_scans=total_scans,
                scam_count=scam_count,
                safe_count=safe_count
            )
        else:
            return "Invalid Username or Password"

    return render_template("login.html")
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form["fullname"]
        email = request.form["email"]
        username = request.form["username"]
        password = request.form["password"]

        new_user = User(
            fullname=fullname,
            email=email,
            username=username,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return "Registration Successful! User saved in database."

    return render_template("register.html")

@app.route("/detect", methods=["GET", "POST"])
def detect():
    if "user" not in session:
        return redirect("/login")
    result = ""
    confidence = ""

    if request.method == "POST":
        message = request.form["message"]

        message_vector = vectorizer.transform([message])

        prediction = model.predict(message_vector)[0]

        probability = model.predict_proba(message_vector)[0]
        confidence = round(max(probability) * 100, 2)

        if prediction == "spam":
            result = "🚨 Scam Detected!"
        else:
            result = "✅ Safe Message"
        new_scan = ScanHistory(
            message=message,
            result=result,
            confidence=confidence
        )

        db.session.add(new_scan)
        db.session.commit()

    return render_template(
        "detect.html",
        result=result,
        confidence=confidence
    )
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")
    scans = ScanHistory.query.order_by(ScanHistory.date.desc()).all()
    return render_template("history.html", scans=scans)
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)