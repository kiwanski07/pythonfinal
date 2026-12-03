from flask import Flask, render_template, request, redirect
import json
import random
from datetime import datetime, date

app = Flask(__name__)

CHEERS = [
    "🎉 Great job! You've completed your task!",
    "🚀 Yayy! You did it!!",
    "⭐ Nothing left to do! Take a break.",
    "🏆 Keep up the momentum!",
    "💪 All done!!!!"
]


def load_data():
    try:
        with open("assignments.json", "r") as file:
            return json.load(file)
    except:
        return {"assignments": []}


def save_data(data):
    with open("assignments.json", "w") as file:
        json.dump(data, file, indent=4)


def calculate_priority(assignment):

    score = 0

    due = datetime.strptime(
        assignment["due_date"], "%Y-%m-%d"
    ).date()

    days = (due - date.today()).days

    if days < 0 and not assignment.get("completed", False):
        return 100 + abs(days)

    if days <= 3:
        score += 3
    elif days <= 7:
        score += 2
    else:
        score += 1

    difficulty = assignment["difficulty"]

    if difficulty <= 2:
        score += 1
    elif difficulty <= 4:
        score += 2
    else:
        score += 3

    worth = assignment["worth"]

    if worth <= 20:
        score += 1
    elif worth <= 50:
        score += 2
    else:
        score += 3

    return score


def get_priority(score):

    if score >= 100:
        return "OVERDUE"

    elif score >= 8:
        return "HIGH"

    elif score >= 6:
        return "MEDIUM"

    return "LOW"


@app.route("/")
def home():

    data = load_data()

    completed_count = sum(
        assignment.get("completed", False)
        for assignment in data["assignments"]
    )

    total_count = len(data["assignments"])

    progress = 0

    if total_count > 0:
        progress = round(
            completed_count / total_count * 100
        )

    return render_template(
        "home.html",
        assignments=data["assignments"],
        completed_count=completed_count,
        total_count=total_count,
        progress=progress
    )


@app.route("/add", methods=["GET", "POST"])
def add():

    if request.method == "POST":

        data = load_data()

        assignment = {
            "name": request.form["name"],
            "due_date": request.form["due_date"],
            "difficulty": int(request.form["difficulty"]),
            "worth": float(request.form["worth"]),
            "completed": False
        }

        data["assignments"].append(assignment)

        save_data(data)

        return redirect("/")

    return render_template("add_assignment.html")


@app.route("/results")
def results():

    data = load_data()

    assignments = data["assignments"]

    assignments.sort(
        key=lambda a: (
            a.get("completed", False),
            a["due_date"],
            -a["worth"],
            -a["difficulty"],
        )
    )

    return render_template(
        "results.html",
        assignments=assignments,
        calculated_priority=calculate_priority,
        get_priority=get_priority
    )

@app.route("/complete/<name>")
def complete(name):

    data = load_data()

    for assignment in data["assignments"]:

        if assignment["name"] == name:
            assignment["completed"] = True
            break

    save_data(data)

    return render_template(
        "completed.html",
        message=random.choice(CHEERS)
    )


@app.route("/delete/<name>")
def delete(name):

    data = load_data()

    data["assignments"] = [
        assignment
        for assignment in data["assignments"]
        if assignment["name"] != name
    ]

    save_data(data)

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)




