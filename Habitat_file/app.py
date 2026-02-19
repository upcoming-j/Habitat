from flask import Flask, request, redirect, flash, render_template, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from habits_db import *


app = Flask(__name__)
app.secret_key = 'cookies'
init_db()
last_7_days = [(datetime.today() - timedelta(days=i)).date() for i in range(6, -1, -1)]


def is_logged():
    return 'user' in session


def current_user():
    username = session.get("user")
    if not username:
        return None
    return User.get_or_none(User.username == username)


@app.route("/")
def index():
    print("Session user:", session.get("user"))
    print("DB user:", User.get_or_none(User.username == session.get("user")))

    if not is_logged():
        return redirect(url_for("login"))

    user = current_user()
    if user is None:
        return redirect(url_for("login"))

    days = HabitStatus.select(HabitStatus.date).distinct().order_by(HabitStatus.date)

    data = {}

    habits = HabitStatus.select().where(HabitStatus.user == user)

    for status in habits:
        habit_name = status.habit_name

        if habit_name not in data:
            data[habit_name] = {}

        data[habit_name][status.date] = status.done

    print(data)

    return render_template("index.html", data=data, today=datetime.today().isoformat(), days=days, last_7_days=last_7_days)


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    data = HabitStatus.select().where(HabitStatus.user == current_user())
    stats = {}

    for status in data:
        habit = status.habit_name

        if habit not in stats:
            stats[habit] = {"done": 0, "missed": 0}

        if status.done:
            stats[habit]["done"] += 1
        else:
            stats[habit]["missed"] += 1

    return render_template('profile.html', username=current_user(), stats=stats)


@app.route("/toggle", methods=["POST"])
def toggle():
    habit_name = request.form.get("habit_name")
    habit_date = request.form.get("habit_date")

    if not habit_name or not habit_date:
        return redirect(url_for("index"))

    real_date = datetime.fromisoformat(habit_date).date()

    status, created = HabitStatus.get_or_create(
        user=current_user(),
        habit_name=habit_name,
        date=real_date,
        defaults={"done": True}
    )

    if not created:
        status.done = not status.done
        status.save()

    return redirect(url_for("index"))


@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form.get('name')
        habit_exists = HabitStatus.select().where(HabitStatus.habit_name == name).exists()

        if habit_exists:
            flash('This habit already exists!')
            redirect(url_for("add"))
        else:
            HabitStatus.create(user=current_user() ,habit_name=name, date=datetime.today(), done=False)
            return redirect(url_for("index"))

    return render_template('add.html')

@app.route('/delete/<habit>', methods=['GET', 'POST'])
def delete(habit):
    HabitStatus.delete().where((HabitStatus.habit_name == habit) & (HabitStatus.user == current_user())).execute()
    flash('Habit deleted!')
    return redirect(url_for("index"))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        username = request.form.get('username')
        password = request.form.get('password')

        if User.select(User.username).where(User.username == username).exists():
            flash('Username already exists!')
            return render_template('register.html')

        else:
            User.create(
                username=username,
                password=generate_password_hash(password)
            )
            flash('User account created!')
            return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.get_or_none(User.username == username)

        if user and check_password_hash(user.password, password):
            session['user'] = user.username
            flash('Login successful!')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password!')
            return redirect(url_for('login'))

    return render_template('login.html')

app.run(debug=True, port=5001)