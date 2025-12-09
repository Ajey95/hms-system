import os
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, current_user, login_required
from models import db, bcrypt, User, Patient, Doctor, Appointment, Treatment
from forms import LoginForm, RegistrationForm, AppointmentForm, TreatmentForm

# --- Configuration ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'my_secret_key_123'
basedir = os.path.abspath(os.path.dirname(__file__))

# FIX: Use a simple relative path for Windows compatibility
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hospital.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# --- Init Extensions ---
db.init_app(app)
bcrypt.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Custom Decorator ---
def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != role:
                flash('Access denied.', 'danger')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# --- Routes ---
@app.route('/')
@app.route('/index')
def index():
    # If user is already logged in, send them to their dashboard
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('doctor_dashboard'))
        elif current_user.role == 'patient':
            return redirect(url_for('patient_dashboard'))
    
    # If NOT logged in, show the Landing Page (index.html)
    return render_template('index.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Login successful.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Login failed. Check username and password.', 'danger')
    return render_template('login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, role=form.role.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        
        if form.role.data == 'patient':
            profile = Patient(name=form.name.data, user_id=user.id)
            db.session.add(profile)
        elif form.role.data == 'doctor':
            profile = Doctor(name=form.name.data, specialization=form.specialization.data, user_id=user.id)
            db.session.add(profile)
        
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- Admin Section ---
@app.route('/admin/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    d_count = Doctor.query.count()
    p_count = Patient.query.count()
    a_count = Appointment.query.count()
    return render_template('admin_dashboard.html', d_count=d_count, p_count=p_count, a_count=a_count)
# --- Admin: View Profiles ---

@app.route('/admin/doctor/<int:doc_id>')
@login_required
@role_required('admin')
def view_doctor(doc_id):
    doctor = Doctor.query.get_or_404(doc_id)
    # Also fetch appointments to show workload
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).order_by(Appointment.date.desc()).all()
    return render_template('doctor_details.html', doctor=doctor, appointments=appointments)

@app.route('/admin/patient/<int:pat_id>')
@login_required
@role_required('admin')
def view_patient(pat_id):
    patient = Patient.query.get_or_404(pat_id)
    # Fetch history
    history = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.date.desc()).all()
    return render_template('patient_details.html', patient=patient, history=history)

# (Optional: Delete functionality as per requirements)
@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@login_required
@role_required('admin')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    # Note: cascading delete might be needed for real production apps
    # For this project, simple deletion is usually sufficient if models are set up right
    db.session.delete(user)
    db.session.commit()
    flash('User removed from system.', 'success')
    return redirect(url_for('admin_dashboard'))
# @app.route('/admin/search')
# @login_required
# @role_required('admin')
# def search():
#     query = request.args.get('query', '')
#     category = request.args.get('category', 'doctor')
#     results = []
    
#     if query:
#         if category == 'doctor':
#             # Logic: Search Name OR Specialization
#             results = Doctor.query.filter(
#                 (Doctor.name.ilike(f'%{query}%')) | 
#                 (Doctor.specialization.ilike(f'%{query}%'))
#             ).all()
#         else:
#             # Logic: Search Name OR Patient ID
#             # We assume ID search is exact match if the query is a number
#             if query.isdigit():
#                 results = Patient.query.filter(
#                     (Patient.name.ilike(f'%{query}%')) | 
#                     (Patient.id == int(query))
#                 ).all()
#             else:
#                 results = Patient.query.filter(Patient.name.ilike(f'%{query}%')).all()
                
#     return render_template('search_results.html', results=results, category=category, query=query)
# In hms_project/app.py

@app.route('/admin/search')
@login_required
@role_required('admin')
def search():
    query = request.args.get('query', '')
    results = []
    
    if query:
        # 1. Search Doctors
        doctors = Doctor.query.filter(
            (Doctor.name.ilike(f'%{query}%')) | 
            (Doctor.specialization.ilike(f'%{query}%'))
        ).all()
        
        # 2. Search Patients (by Name or ID)
        if query.isdigit():
            patients = Patient.query.filter(
                (Patient.name.ilike(f'%{query}%')) | 
                (Patient.id == int(query))
            ).all()
        else:
            patients = Patient.query.filter(Patient.name.ilike(f'%{query}%')).all()
            
        # 3. Combine results and tag them so the HTML knows which is which
        # Format: (Object, 'Type_String')
        for d in doctors:
            results.append((d, 'doctor'))
        for p in patients:
            results.append((p, 'patient'))
            
    return render_template('search_results.html', results=results, query=query)
# --- Doctor Section ---
@app.route('/doctor/dashboard')
@login_required
@role_required('doctor')
def doctor_dashboard():
    appointments = Appointment.query.filter_by(doctor_id=current_user.doctor.id).order_by(Appointment.date).all()
    return render_template('doctor_dashboard.html', appointments=appointments)

@app.route('/doctor/complete/<int:apt_id>', methods=['GET', 'POST'])
@login_required
@role_required('doctor')
def complete_appointment(apt_id):
    apt = Appointment.query.get_or_404(apt_id)
    
    # Security Check
    if apt.doctor_id != current_user.doctor.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('doctor_dashboard'))
    
    # 🛑 Immutability Check (Your Requirement)
    # If already completed, prevent changes and redirect
    if apt.status == 'Completed':
        flash('This record is finalized and cannot be edited.', 'warning')
        return redirect(url_for('doctor_dashboard'))
    
    form = TreatmentForm()
    
    if form.validate_on_submit():
        # 📅 Date Validation Logic (Your Requirement)
        if form.follow_up_required.data == 'yes':
            if not form.next_appointment_date.data:
                flash('Please select a date for the follow-up.', 'danger')
                return render_template('treatment_form.html', form=form, appointment=apt)
            if form.next_appointment_date.data <= datetime.today().date():
                flash('Follow-up date must be in the future.', 'danger')
                return render_template('treatment_form.html', form=form, appointment=apt)

        # Create the record
        treatment = Treatment(
            chief_complaint=form.chief_complaint.data,
            diagnosis=form.diagnosis.data,
            prescription=form.prescription.data,
            notes=form.notes.data,
            follow_up_required=form.follow_up_required.data,
            next_appointment_date=form.next_appointment_date.data,
            appointment_id=apt.id
        )
        
        db.session.add(treatment)
        apt.status = 'Completed' # Update status
        db.session.commit()
        
        flash('Medical record finalized successfully.', 'success')
        return redirect(url_for('doctor_dashboard'))
    
    return render_template('treatment_form.html', form=form, appointment=apt)
# --- Patient Section ---
@app.route('/patient/dashboard')
@login_required
@role_required('patient')
def patient_dashboard():
    my_appts = Appointment.query.filter_by(patient_id=current_user.patient.id).order_by(Appointment.date).all()
    return render_template('patient_dashboard.html', appointments=my_appts)

@app.route('/patient/book', methods=['GET', 'POST'])
@login_required
@role_required('patient')
def book_appointment():
    form = AppointmentForm()
    form.doctor.choices = [(d.id, f"{d.name} ({d.specialization})") for d in Doctor.query.all()]
    if form.validate_on_submit():
        apt_dt = datetime.combine(form.date.data, form.time.data)
        if Appointment.query.filter_by(doctor_id=form.doctor.data, date=apt_dt).first():
            flash('Slot unavailable.', 'danger')
        else:
            new_apt = Appointment(
                date=apt_dt, 
                patient_id=current_user.patient.id, 
                doctor_id=form.doctor.data
            )
            db.session.add(new_apt)
            db.session.commit()
            flash('Booked successfully!', 'success')
            return redirect(url_for('patient_dashboard'))
    return render_template('book_appointment.html', form=form)

# --- Main Block ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Auto-create admin if missing
        if not User.query.filter_by(role='admin').first():
            admin = User(username='admin', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created!")
            
    app.run(debug=True)