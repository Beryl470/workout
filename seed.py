from app import create_app, db
from app.models import Workout, Exercise, WorkoutExercise
from datetime import date, timedelta

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    ex1 = Exercise(name='Push-up', category='strength', equipment_needed=False)
    ex2 = Exercise(name='Running', category='cardio', equipment_needed=False)
    ex3 = Exercise(name='Bench Press', category='strength', equipment_needed=True)
    ex4 = Exercise(name='Yoga', category='flexibility', equipment_needed=False)

    db.session.add_all([ex1, ex2, ex3, ex4])
    db.session.commit()

    w1 = Workout(date=date.today() - timedelta(days=2), duration_minutes=45, notes='Upper body day')
    w2 = Workout(date=date.today() - timedelta(days=1), duration_minutes=30, notes='Cardio blast')
    db.session.add_all([w1, w2])
    db.session.commit()

    we1 = WorkoutExercise(workout_id=w1.id, exercise_id=ex1.id, reps=15, sets=3)
    we2 = WorkoutExercise(workout_id=w1.id, exercise_id=ex3.id, reps=10, sets=4)
    we3 = WorkoutExercise(workout_id=w2.id, exercise_id=ex2.id, duration_seconds=1800)

    db.session.add_all([we1, we2, we3])
    db.session.commit()

    print("Database seeded successfully!")
