from flask import Flask, render_template, request, redirect, url_for, session, flash
from mongoengine import (
    connect,
    Document,
    StringField
)

app = Flask(__name__)
app.secret_key = "secretkey"

# ---------------- MongoDB Connection ----------------
connect(
    db="student_portal",
    host="localhost",
    port=27017
)

# ---------------- Models ----------------
class User(Document):
    username = StringField(required=True, unique=True)
    password = StringField(required=True)
    role = StringField(required=True)
    department = StringField(required=True)

class Leave(Document):
    username = StringField(required=True)
    reason = StringField(required=True)
    status = StringField(default="Pending")

class Complaint(Document):
    username = StringField(required=True)
    complaint = StringField(required=True)

class Event(Document):
    title = StringField(required=True)
    description = StringField(required=True)

# ---------------- Routes ----------------
@app.route('/')
def landing():
    return render_template('landing.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        department = request.form['department']

        if User.objects(username=username).first():
            flash("Username already exists!")
            return redirect(url_for('register'))

        user = User(
            username=username,
            password=password,
            role=role,
            department=department
        )
        user.save()

        flash("Registered successfully! Please login.")
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        department = request.form['department']

        user = User.objects(
            username=username,
            password=password,
            role=role,
            department=department
        ).first()

        if user:
            session['username'] = username
            session['role'] = role

            if role == 'student':
                return redirect(url_for('student_dashboard'))
            else:
                return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid credentials!")
            return redirect(url_for('login'))

    return render_template('login.html')


# ---------------- Student Routes ----------------
@app.route('/student/dashboard')
def student_dashboard():
    if 'username' not in session or session['role'] != 'student':
        return redirect(url_for('login'))

    return render_template(
        'student_dashboard.html',
        username=session['username']
    )


@app.route('/student/apply_leave', methods=['GET', 'POST'])
def apply_leave():
    if 'username' not in session or session['role'] != 'student':
        return redirect(url_for('login'))

    if request.method == 'POST':
        reason = request.form['reason']
        leave = Leave(
            username=session['username'],
            reason=reason
        )
        leave.save()

        flash("Leave submitted successfully!")
        return redirect(url_for('student_dashboard'))

    return render_template('apply_leave.html')


@app.route('/student/raise_complaint', methods=['GET', 'POST'])
def raise_complaint():
    if 'username' not in session or session['role'] != 'student':
        return redirect(url_for('login'))

    if request.method == 'POST':
        complaint_text = request.form['complaint']
        complaint = Complaint(
            username=session['username'],
            complaint=complaint_text
        )
        complaint.save()

        flash("Complaint submitted successfully!")
        return redirect(url_for('student_dashboard'))

    return render_template('raise_complaint.html')


@app.route('/student/events')
def student_events():
    events = Event.objects()
    return render_template('events.html', events=events)


# ---------------- Admin Routes ----------------
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'username' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    return render_template(
        'admin_dashboard.html',
        username=session['username']
    )


@app.route('/admin/view_leaves')
def view_leaves():
    leaves = Leave.objects()
    return render_template('view_leaves.html', leaves=leaves)


@app.route('/admin/update_leave/<leave_id>/<action>')
def update_leave(leave_id, action):
    leave = Leave.objects(id=leave_id).first()

    if leave:
        if action == 'accept':
            leave.status = "Accepted"
        elif action == 'reject':
            leave.status = "Rejected"
        leave.save()

    return redirect(url_for('view_leaves'))


@app.route('/admin/view_complaints')
def view_complaints():
    complaints = Complaint.objects()
    return render_template('view_complaints.html', complaints=complaints)


@app.route('/admin/create_event', methods=['GET', 'POST'])
def create_event():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']

        event = Event(
            title=title,
            description=description
        )
        event.save()

        flash("Event created successfully!")
        return redirect(url_for('admin_dashboard'))

    return render_template('create_event.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('landing'))


if __name__ == '__main__':
    app.run(debug=True)
