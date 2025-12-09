from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField, RadioField
from wtforms.fields import DateField, TimeField
from wtforms.validators import DataRequired, Length, EqualTo, ValidationError, Optional
from models import User
from datetime import datetime

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=100)])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', choices=[('patient', 'Patient'), ('doctor', 'Doctor')], validators=[DataRequired()])
    name = StringField('Full Name', validators=[DataRequired()])
    specialization = StringField('Specialization (if Doctor)')
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is taken. Please choose another.')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class AppointmentForm(FlaskForm):
    doctor = SelectField('Doctor', coerce=int, validators=[DataRequired()])
    date = DateField('Date', validators=[DataRequired()], format='%Y-%m-%d', default=datetime.today)
    time = TimeField('Time', validators=[DataRequired()]) 
    submit = SubmitField('Book Appointment')

    def validate_date(self, date):
        if date.data < datetime.today().date():
            raise ValidationError('Cannot book an appointment in the past.')

class TreatmentForm(FlaskForm):
    chief_complaint = TextAreaField('Chief Complaint', validators=[DataRequired()])
    diagnosis = TextAreaField('Diagnosis', validators=[DataRequired()])
    prescription = TextAreaField('Prescription', validators=[DataRequired()])
    notes = TextAreaField('Additional Notes', validators=[Optional()])
    follow_up_required = RadioField('Follow-up Required?', choices=[('yes', 'Yes'), ('no', 'No')], default='no')
    next_appointment_date = DateField('Next Appointment Date', format='%Y-%m-%d', validators=[Optional()])
    submit = SubmitField('Finalize Record')