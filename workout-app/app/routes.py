from flask import Blueprint, request, jsonify
from app import db
from app.models import Workout, Exercise, WorkoutExercise
from app.schemas import (
    workout_schema, workouts_schema, 
    exercise_schema, exercises_schema,
    workout_exercise_schema
)
from marshmallow import ValidationError

api_bp = Blueprint('api', __name__)

@api_bp.route('/workouts', methods=['GET'])
def get_workouts():
    workouts = Workout.query.all()
    result = workouts_schema.dump(workouts)
    return jsonify(result), 200

@api_bp.route('/workouts/<int:id>', methods=['GET'])
def get_workout(id):
    workout = Workout.query.get_or_404(id)
    result = workout_schema.dump(workout)
    return jsonify(result), 200

@api_bp.route('/workouts', methods=['POST'])
def create_workout():
    try:
        data = workout_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    workout = Workout(**data)
    db.session.add(workout)
    db.session.commit()
    result = workout_schema.dump(workout)
    return jsonify(result), 201

@api_bp.route('/workouts/<int:id>', methods=['DELETE'])
def delete_workout(id):
    workout = Workout.query.get_or_404(id)
    db.session.delete(workout)
    db.session.commit()
    return '', 204

@api_bp.route('/exercises', methods=['GET'])
def get_exercises():
    exercises = Exercise.query.all()
    result = exercises_schema.dump(exercises)
    return jsonify(result), 200

@api_bp.route('/exercises/<int:id>', methods=['GET'])
def get_exercise(id):
    exercise = Exercise.query.get_or_404(id)
    result = exercise_schema.dump(exercise)
    result['workouts'] = [
        {
            'id': w.id,
            'date': w.date.isoformat(),
            'duration_minutes': w.duration_minutes,
            'notes': w.notes
        }
        for w in exercise.workouts
    ]
    return jsonify(result), 200

@api_bp.route('/exercises', methods=['POST'])
def create_exercise():
    try:
        data = exercise_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    existing = Exercise.query.filter_by(name=data['name']).first()
    if existing:
        return jsonify({'error': 'Exercise with that name already exists'}), 409

    exercise = Exercise(**data)
    db.session.add(exercise)
    db.session.commit()
    result = exercise_schema.dump(exercise)
    return jsonify(result), 201

@api_bp.route('/exercises/<int:id>', methods=['DELETE'])
def delete_exercise(id):
    exercise = Exercise.query.get_or_404(id)
    db.session.delete(exercise)
    db.session.commit()
    return '', 204

@api_bp.route('/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises', methods=['POST'])
def add_exercise_to_workout(workout_id, exercise_id):
    workout = Workout.query.get_or_404(workout_id)
    exercise = Exercise.query.get_or_404(exercise_id)

    try:
        data = workout_exercise_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    workout_exercise = WorkoutExercise(
        workout_id=workout_id,
        exercise_id=exercise_id,
        reps=data.get('reps'),
        sets=data.get('sets'),
        duration_seconds=data.get('duration_seconds')
    )
    db.session.add(workout_exercise)
    db.session.commit()
    result = workout_exercise_schema.dump(workout_exercise)
    return jsonify(result), 201
