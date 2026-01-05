from flask_mongoengine import MongoEngine
from datetime import datetime

db = MongoEngine()

class User(db.Document):
    username = db.StringField(required=True, unique=True)
    role = db.StringField(required=True, choices=['student', 'admin'])

class Leave(db.Document):
    student = db.ReferenceField(User, required=True)
    start_date = db.DateField(required=True)
    end_date = db.DateField(required=True)
    status = db.StringField(default="Pending", choices=['Pending', 'Approved', 'Rejected'])
    applied_on = db.DateTimeField(default=datetime.utcnow)

class Event(db.Document):
    title = db.StringField(required=True)
    description = db.StringField(required=True)
    date = db.StringField()
class Complaint(db.Document):
    username = db.StringField(required=True)
    department = db.StringField(required=True)   # <-- add this line
    complaint_text = db.StringField(required=True)
    status = db.StringField(default="Pending")   # Pending / Resolved

