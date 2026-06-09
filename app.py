from flask import Flask, render_template, request, redirect, url_for
import os
import PyPDF2
import matplotlib.pyplot as plt

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = 'uploads'

SKILLS = ["python", "java", "html", "css", "sql", "flask"]

# ---------- LOGIN ----------
@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "leela" and password == "2007":
            return redirect(url_for("dashboard"))
        else:
            return "Invalid Login ❌"

    return render_template("login.html")


# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ---------- UPLOAD ----------
@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["resume"]

    os.makedirs("uploads", exist_ok=True)
    path = os.path.join("uploads", file.filename)
    file.save(path)

    text = ""
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text().lower()

    found = [s for s in SKILLS if s in text]
    score = int(len(found) / len(SKILLS) * 100)

    suggestions = []
    if "python" not in found:
        suggestions.append("Learn Python")
    if "sql" not in found:
        suggestions.append("Learn SQL")
    if score < 50:
        suggestions.append("Improve skills")

    os.makedirs("static", exist_ok=True)

    plt.bar(["Matched", "Missing"], [len(found), len(SKILLS)-len(found)])
    plt.title("ATS Score")
    plt.savefig("static/graph.png")
    plt.close()

    return render_template(
        "dashboard.html",
        skills=found,
        score=score,
        suggestions=suggestions
    )


if __name__ == "__main__":
    app.run(debug=True)