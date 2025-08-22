from flask import Flask, render_template, request, redirect, url_for, flash
import json, os
import plotly.express as px
import pandas as pd
from plotly.offline import plot

app = Flask(__name__)
app.secret_key = "secret123"

DATA_FILE = "data.json"

# ---- Utility functions ----
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---- Routes ----
@app.route("/")
def dashboard():
    data = load_data()
    print("Loaded data:", data)

    rows = []
    for roll, details in data.items():
        for subj, score in details.get("subjects", {}).items():
            rows.append({
                "Roll": roll,
                "Name": details["name"],
                "Subject": subj,
                "Score": score
            })

    graphs = []

    if rows:
        import pandas as pd
        import plotly.express as px
        from plotly.offline import plot

        df = pd.DataFrame(rows)
        print("DataFrame head:\n", df.head())  # debug

        # 1. Bar chart
        fig1 = px.bar(df, x="Name", y="Score", color="Subject",
                      barmode="group", title="Student Performance by Subject")
        graphs.append(plot(fig1, output_type="div"))

        # 2. Pie chart (average per subject)
        avg_subject = df.groupby("Subject")["Score"].mean().reset_index()
        fig2 = px.pie(avg_subject, names="Subject", values="Score",
                      title="Average Score Distribution by Subject")
        graphs.append(plot(fig2, output_type="div"))

        # 3. Line chart
        fig3 = px.line(df, x="Subject", y="Score", color="Name",
                       markers=True, title="Score Trend Across Subjects")
        graphs.append(plot(fig3, output_type="div"))

    else:
        graphs.append("<p>No data available yet.</p>")

    print("Generated graphs:", len(graphs))  # debug
    return render_template("dashboard.html", graphs=graphs)

@app.route("/students")
def students():
    data = load_data()
    return render_template("students.html", students=data)

@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        roll = request.form["roll"]
        name = request.form["name"]

        data = load_data()
        if roll in data:
            flash("Roll number already exists!", "danger")
        else:
            data[roll] = {"name": name, "subjects": {}}
            save_data(data)
            flash("Student added successfully!", "success")
        return redirect(url_for("students"))

    return render_template("add_student.html")

@app.route("/remove_student/<roll>")
def remove_student(roll):
    data = load_data()
    if roll in data:
        del data[roll]
        save_data(data)
        flash("Student removed successfully!", "success")
    return redirect(url_for("students"))

@app.route("/add_score/<roll>", methods=["POST"])
def add_score(roll):
    subject = request.form["subject"]
    score = request.form["score"]

    data = load_data()
    if roll in data:
        data[roll]["subjects"][subject] = int(score)
        save_data(data)
        flash("Score added successfully!", "success")
    return redirect(url_for("students"))

if __name__ == "__main__":
    app.run(debug=True)
