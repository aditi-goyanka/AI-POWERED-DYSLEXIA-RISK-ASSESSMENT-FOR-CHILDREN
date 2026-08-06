from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3, os, cv2
from db import init_db
from utils.predict import predict_handwriting
from reportlab.platypus import SimpleDocTemplate, Paragraph

app = Flask(__name__)
app.secret_key = "secret"

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

init_db()

# ---------------- AUTH ----------------

@app.route("/")
def home():
    return render_template("login.html")

@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO users (name,email,password) VALUES (?,?,?)",
                  (request.form["name"], request.form["email"], request.form["password"]))
        conn.commit()
        conn.close()
        return redirect("/")
    return render_template("signup.html")

@app.route("/login", methods=["POST"])
def login():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email=? AND password=?",
              (request.form["email"], request.form["password"]))
    user = c.fetchone()
    conn.close()

    if user:
        session["user_id"] = user[0]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO results VALUES (?,?,?,?)",
                  (user[0], 0, 0, 0))
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return "Invalid Login"

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

# ---------------- PROFILE ----------------

@app.route("/profile", methods=["GET","POST"])
def profile():
    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("CREATE TABLE IF NOT EXISTS profile (user_id INTEGER, name TEXT, age TEXT, gender TEXT)")
        c.execute("INSERT OR REPLACE INTO profile VALUES (?,?,?,?)",
                  (session["user_id"], name, age, gender))
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("profile.html")

# ---------------- EYE TEST UI ----------------

@app.route("/eye_test")
def eye_test():
    return render_template("eye.html")

# ---------------- EYE CAMERA LOGIC ----------------

@app.route("/start_eye")
def start_eye():

    cap = cv2.VideoCapture(0)
    eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

    frames = 0
    blink = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        eyes = eye_cascade.detectMultiScale(gray, 1.3, 5)

        frames += 1
        if len(eyes) == 0:
            blink += 1

        cv2.imshow("Eye Test - Press Q to Exit", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    score = min(1.0, (blink / frames) + 0.5)

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("UPDATE results SET eye=? WHERE user_id=?",
              (score, session["user_id"]))
    conn.commit()
    conn.close()

    return "Eye Test Completed! Close this tab."

# ---------------- HANDWRITING ----------------

@app.route("/handwriting")
def handwriting():
    return render_template("handwriting.html")

@app.route("/upload_handwriting", methods=["POST"])
def upload_handwriting():

    file = request.files["file"]

    if file.filename == "":
        return "No file selected"

    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)

    score = predict_handwriting(path)

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("UPDATE results SET writing=? WHERE user_id=?",
              (score, session["user_id"]))
    conn.commit()
    conn.close()

    return redirect("/dashboard")

# ---------------- COGNITIVE ----------------

@app.route("/cognitive")
def cognitive():
    return render_template("cognitive.html")

# AJAX MATH SAVE
@app.route("/submit_math_ajax")
def submit_math_ajax():
    score = float(request.args.get("score"))

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("UPDATE results SET cognitive=? WHERE user_id=?",
              (score, session["user_id"]))
    conn.commit()
    conn.close()

    return "OK"

# MAZE SAVE
@app.route("/submit_maze")
def submit_maze():
    time = int(request.args.get("time"))

    score = max(0, 1 - time / 60)

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("UPDATE results SET cognitive=? WHERE user_id=?",
              (score, session["user_id"]))
    conn.commit()
    conn.close()

    return "OK"

# ---------------- FINAL RESULT ----------------

@app.route("/final_result")
def final_result():

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT eye,writing,cognitive FROM results WHERE user_id=?",
              (session["user_id"],))
    data = c.fetchone()

    if data is None:
        return "No data"

    eye, writing, cognitive = data

    final_score = (0.4 * eye + 0.3 * writing + 0.3 * cognitive)

    if final_score < 0.4:
        final = "Normal"
    elif final_score < 0.7:
        final = "At Risk"
    else:
        final = "Dyslexic"

    risk = round(final_score * 100, 2)

    return render_template("result.html",
                           eye=round(eye * 100, 2),
                           writing=round(writing * 100, 2),
                           cognitive=round(cognitive * 100, 2),
                           final=final,
                           risk=risk)

# ---------------- PDF ----------------

@app.route("/download")
def download():

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT eye,writing,cognitive FROM results WHERE user_id=?",
              (session["user_id"],))
    data = c.fetchone()

    if data is None:
        return "No data"

    eye, writing, cognitive = data

    final_score = (0.4 * eye + 0.3 * writing + 0.3 * cognitive)

    if final_score < 0.4:
        final = "Normal"
    elif final_score < 0.7:
        final = "At Risk"
    else:
        final = "Dyslexic"

    risk = round(final_score * 100, 2)

    file_path = "report.pdf"
    doc = SimpleDocTemplate(file_path)

    content = []
    content.append(Paragraph(f"Final Classification: {final}"))
    content.append(Paragraph(f"Risk Percentage: {risk}%"))
    content.append(Paragraph(f"Eye Score: {round(eye*100,2)}%"))
    content.append(Paragraph(f"Writing Score: {round(writing*100,2)}%"))
    content.append(Paragraph(f"Cognitive Score: {round(cognitive*100,2)}%"))

    doc.build(content)

    return send_file(file_path, as_attachment=True)

# ---------------- RUN ----------------

if __name__ == "__main__":
    app.run(debug=True)