from .. import db
from datetime import datetime
from sqlalchemy import JSON

class User(db.Model):
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True)
    created_at = db.Column(db.String, default=lambda: datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    last_login = db.Column(db.String)
    
    # 关系
    health_records = db.relationship('HealthRecord', backref='user', lazy=True)
    gad7_assessments = db.relationship('GAD7Assessment', backref='user', lazy=True)
    favorite_actions = db.relationship('FavoriteAction', backref='user', lazy=True)

class HealthRecord(db.Model):
    __tablename__ = 'health_records'
    
    record_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    analysis_time = db.Column(db.String, default=lambda: datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    overall_score = db.Column(db.Integer)
    spine_score = db.Column(db.Integer)
    joint_score = db.Column(db.Integer)
    alignment_score = db.Column(db.Integer)
    balance_score = db.Column(db.Integer)
    symptoms = db.Column(db.Text)
    recommendations = db.Column(db.Text)

class GAD7Assessment(db.Model):
    __tablename__ = 'gad7_assessments'
    
    assessment_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    assessment_date = db.Column(db.String, default=lambda: datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    total_score = db.Column(db.Integer)
    severity_level = db.Column(db.String(50))
    answers = db.Column(db.Text)  # 存储JSON格式的答案

class FavoriteAction(db.Model):
    __tablename__ = 'favorite_actions'
    
    favorite_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    action_id = db.Column(db.Integer, db.ForeignKey('actions.action_id'), nullable=False)  # 关联动作ID
    action_name = db.Column(db.String(255))
    added_at = db.Column(db.String, default=lambda: datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

class Symptom(db.Model):
    __tablename__ = 'symptoms'
    
    symptom_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    symptom_name = db.Column(db.String(255), unique=True, nullable=False)
    description = db.Column(db.Text)

class Action(db.Model):
    __tablename__ = 'actions'
    
    action_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    action_name = db.Column(db.String(255), unique=True, nullable=False)
    description = db.Column(db.Text)
    benefit = db.Column(db.Text)
    difficulty = db.Column(db.String(50))
    teaching_steps = db.Column(db.Text)  # JSON格式存储教学步骤

class SymptomAction(db.Model):
    __tablename__ = 'symptom_action'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    symptom_id = db.Column(db.Integer, db.ForeignKey('symptoms.symptom_id'), nullable=False)
    action_id = db.Column(db.Integer, db.ForeignKey('actions.action_id'), nullable=False)