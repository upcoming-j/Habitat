from peewee import *
from datetime import date

habits = []

db = SqliteDatabase('habits.sqlite')

class BaseModel(Model):
    class Meta:
        database = db


class User(BaseModel):
    username = CharField(unique=True)
    password = CharField()


class HabitStatus(BaseModel):
    user = ForeignKeyField(User, backref='habits')
    habit_name = CharField()
    date = DateField()
    done = BooleanField(default=False)

    class Meta:
        indexes = (
            (('user', 'habit_name', 'date'), True),
        )


def init_db():
    db.connect()
    db.create_tables([HabitStatus, User])