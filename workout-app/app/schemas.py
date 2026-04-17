from marshmallow import Schema, fields, validate, validates, ValidationError
from datetime import date

class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=3, error="Name must be at least 3 characters"))
    category = fields.Str(required=True, validate=validate.OneOf(
        ['strength', 'cardio', 'flexibility', 'balance'],
        error="Category must be one of: strength, cardio, flexibility, balance"
    ))
    equipment_needed = fields.Boolean(required=False, missing=False)

    @validates('name')
    def validate_name_not_empty(self, value):
        if not value.strip():
            raise ValidationError("Name cannot be empty or whitespace only.")

class WorkoutExerciseDetailSchema(Schema):
    exercise = fields.Nested('ExerciseSchema')
    reps = fields.Int()
    sets = fields.Int()
    duration_seconds = fields.Int()

class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, validate=validate.Range(min=1, error="Duration must be positive"))
    notes = fields.Str(allow_none=True)
    exercises = fields.List(fields.Nested(WorkoutExerciseDetailSchema, only=('exercise', 'reps', 'sets', 'duration_seconds')))

    @validates('date')
    def validate_date_not_future(self, value):
        if value > date.today():
            raise ValidationError("Workout date cannot be in the future.")

class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(required=True)
    exercise_id = fields.Int(required=True)
    reps = fields.Int(allow_none=True, validate=validate.Range(min=1))
    sets = fields.Int(allow_none=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(allow_none=True, validate=validate.Range(min=1))

    @validates('schema')
    def validate_performance_data(self, data, **kwargs):
        has_reps_sets = ('reps' in data and data['reps'] is not None and 
                         'sets' in data and data['sets'] is not None)
        has_duration = 'duration_seconds' in data and data['duration_seconds'] is not None
        if not (has_reps_sets or has_duration):
            raise ValidationError("Must provide either reps and sets together, or duration_seconds.")
        if has_reps_sets and has_duration:
            raise ValidationError("Provide either reps/sets OR duration_seconds, not both.")
        return data

class WorkoutSimpleSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date()
    duration_minutes = fields.Int()
    notes = fields.Str()

exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSimpleSchema(many=True)
workout_exercise_schema = WorkoutExerciseSchema()
