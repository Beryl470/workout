from datetime import date
from app import db
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates

class Exercise(db.Model):
    __tablename__ = 'exercises'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    equipment_needed = db.Column(db.Boolean, default=False, nullable=False)

    __table_args__ = (
        UniqueConstraint('name', name='uq_exercise_name'),
        CheckConstraint("category IN ('strength', 'cardio', 'flexibility', 'balance')", 
                        name='ck_exercise_category'),
    )

    workout_exercises = db.relationship('WorkoutExercise', back_populates='exercise', cascade='all, delete-orphan')
    workouts = db.relationship('Workout', secondary='workout_exercises', back_populates='exercises', viewonly=True)

    @validates('name')
    def validate_name(self, key, name):
        if not name or len(name.strip()) < 3:
            raise ValueError("Exercise name must be at least 3 characters long.")
        return name.strip()

    @validates('category')
    def validate_category(self, key, category):
        allowed = ['strength', 'cardio', 'flexibility', 'balance']
        if category.lower() not in allowed:
            raise ValueError(f"Category must be one of: {', '.join(allowed)}")
        return category.lower()

    def __repr__(self):
        return f'<Exercise {self.name}>'

class Workout(db.Model):
    __tablename__ = 'workouts'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)

    __table_args__ = (
        CheckConstraint('duration_minutes > 0', name='ck_workout_duration_positive'),
    )

    workout_exercises = db.relationship('WorkoutExercise', back_populates='workout', cascade='all, delete-orphan')
    exercises = db.relationship('Exercise', secondary='workout_exercises', back_populates='workouts', viewonly=True)

    @validates('date')
    def validate_date(self, key, workout_date):
        if workout_date > date.today():
            raise ValueError("Workout date cannot be in the future.")
        return workout_date

    @validates('duration_minutes')
    def validate_duration(self, key, duration):
        if duration <= 0:
            raise ValueError("Duration must be a positive integer.")
        return duration

    def __repr__(self):
        return f'<Workout {self.date}>'

class WorkoutExercise(db.Model):
    __tablename__ = 'workout_exercises'

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    reps = db.Column(db.Integer, nullable=True)
    sets = db.Column(db.Integer, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)

    __table_args__ = (
        CheckConstraint('reps IS NULL OR reps > 0', name='ck_reps_positive'),
        CheckConstraint('sets IS NULL OR sets > 0', name='ck_sets_positive'),
        CheckConstraint('duration_seconds IS NULL OR duration_seconds > 0', name='ck_duration_positive'),
        CheckConstraint('(reps IS NOT NULL AND sets IS NOT NULL) OR duration_seconds IS NOT NULL',
                        name='ck_either_reps_sets_or_duration'),
    )

    workout = db.relationship('Workout', back_populates='workout_exercises')
    exercise = db.relationship('Exercise', back_populates='workout_exercises')

    @validates('reps', 'sets', 'duration_seconds')
    def validate_positive(self, key, value):
        if value is not None and value <= 0:
            raise ValueError(f"{key} must be positive.")
        return value

    @validates('workout_id', 'exercise_id')
    def validate_foreign_keys(self, key, value):
        if not value:
            raise ValueError(f"{key} cannot be null.")
        return value

    def __repr__(self):
        return f'<WorkoutExercise Workout:{self.workout_id} Exercise:{self.exercise_id}>'
