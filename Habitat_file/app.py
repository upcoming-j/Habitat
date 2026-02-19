from flask import Flask, request, redirect, flash, render_template, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from habits_db import *
from peewee import *


app = Flask(__name__)
app.secret_key = 'cookies'
day = datetime.today().weekday()


def is_logged():
    return 'username' in session


def current_user():
    return HabitStatus.get_or_none(HabitStatus.user == session['user'])


@app.route("/")
def index():
    if not is_logged():
        return redirect(url_for("login"))

    user = current_user()
    if user is None:
        return redirect(url_for("login"))

    habit_list = HabitStatus.select(HabitStatus.habit_name).where(HabitStatus.user == user).distinct()
    days = HabitStatus.select(HabitStatus.date).distinct().order_by(HabitStatus.date)

    data = {}

    for habit in habit_list:

        days_status = {}

        for day in HabitStatus.get_or_none(
            HabitStatus.date).where(HabitStatus.habit_name == habit):

            for status in HabitStatus.get_or_none(
                HabitStatus.date).where(HabitStatus.habit_name == habit):

                days_status[day] = status

        data[habit] = days_status

    return render_template("index.html", habit_data=data, today=datetime.today, days=days)


@app.route('/profile', methods=['GET', 'POST'])
def profile():
    return render_template('profile.html')


@app.route("/toggle", methods=["POST"])
def toggle():
    habit_name = request.form["habit_info"][0]
    habit_date = request.form["habit_info"][1]
    habit_done = request.form["habit_info"][2]

    real_date = datetime.fromisoformat(habit_date).date()

    status, created = HabitStatus.get_or_create(
        user=current_user(),
        habit_name=habit_name,
        date=real_date,
        defaults={"done": True}
    )

    status.done = not status.done
    status.save()

    return redirect(url_for("index"))


@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form.get('name')
        habit_exists = HabitStatus.select().where(HabitStatus.habit_name == name).exists()

        if habit_exists:
            HabitStatus.create(habit_name=name, date=datetime.today, done=False)
            return redirect(url_for("index"))

        else:
            flash('This habit already exists!')

    return render_template('add.html')

@app.route('/delete', methods=['GET', 'POST'])
def delete(habit):
    HabitStatus.delete().where(HabitStatus.habit_name == habit)
    flash('Habit deleted!')
    return redirect(url_for("index"))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == "POST":
        username = request.form.get('username')
        password = request.form.get('password')

        if HabitStatus.select(HabitStatus.user).where(HabitStatus.user == username).exists():
            flash('Username already exists!')
            return render_template('register.html')

        else:
            HabitStatus.create(username=username, password=generate_password_hash(password))
            flash('User account created!')
            return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        username = request.form.get('username')
        password = request.form.get('password')

        if User.select(User.username, User.password).where(User.username == username, User.password == check_password_hash(User.password, password)).exists():
            session['user'] = username
            flash('Login successful!')

        else:
            flash('Invalid username or password!')
            return redirect(url_for('login'))

    return render_template('login.html')

app.run(debug=True, port=5001)