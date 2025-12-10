from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_user, logout_user, login_required, current_user
from .. import db
from ..models import User
from .models import Grade, Subject
from .forms import GradeForm, LoginForm, RegisterForm, SearchForm

grades_bp = Blueprint('grades', __name__, template_folder='templates')

@grades_bp.route('/')
def index():
	# list grades, with optional search and sort
	form = SearchForm(request.args)
	q = request.args.get('q', type=str, default='')
	sort = request.args.get('sort', 'created_at')

	query = Grade.query.join(Subject)
	if q:
		query = query.filter(Subject.name.ilike(f"%{q}%"))

	if sort == 'score':
		query = query.order_by(Grade.score.desc())
	else:
		query = query.order_by(Grade.created_at.desc())

	grades = query.all()
	return render_template('list.html', grades=grades, form=form, q=q, sort=sort)

@grades_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
	form = GradeForm()
	# populate subjects
	form.subject_id.choices = [(s.id, s.name) for s in Subject.query.order_by(Subject.name).all()]

	if form.validate_on_submit():
		grade = Grade(score=form.score.data, comment=form.comment.data,
					  subject_id=form.subject_id.data, owner=current_user)
		db.session.add(grade)
		db.session.commit()
		flash('Grade created.', 'success')
		return redirect(url_for('grades.index'))

	return render_template('form.html', form=form, action='Create')

@grades_bp.route('/<int:grade_id>')
def detail(grade_id):
	grade = Grade.query.get_or_404(grade_id)
	return render_template('detail.html', grade=grade)

@grades_bp.route('/<int:grade_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(grade_id):
	grade = Grade.query.get_or_404(grade_id)
	if grade.owner_id != current_user.id:
		abort(403)

	form = GradeForm(obj=grade)

	# populate subject choices and set the current selection
	form.subject_id.choices = [(s.id, s.name) for s in Subject.query.order_by(Subject.name).all()]
	if request.method == 'GET':
		form.subject_id.data = grade.subject_id

	if form.validate_on_submit():
		grade.score = form.score.data
		grade.comment = form.comment.data
		grade.subject_id = form.subject_id.data
		db.session.commit()
		flash('Grade updated.', 'success')
		return redirect(url_for('grades.detail', grade_id=grade.id))

	return render_template('form.html', form=form, action='Edit')

@grades_bp.route('/<int:grade_id>/delete', methods=['POST'])
@login_required
def delete(grade_id):
	grade = Grade.query.get_or_404(grade_id)
	if grade.owner_id != current_user.id:
		abort(403)
	db.session.delete(grade)
	db.session.commit()
	flash('Grade deleted.', 'success')
	return redirect(url_for('grades.index'))

# --- Authentication routes local to this blueprint ---
@grades_bp.route('/register', methods=['GET', 'POST'])
def register():
	form = RegisterForm()
	if form.validate_on_submit():
		if User.query.filter_by(username=form.username.data).first():
			flash('Username already taken', 'warning')
		else:
			user = User(username=form.username.data)
			user.set_password(form.password.data)
			db.session.add(user)
			db.session.commit()
			login_user(user)
			flash('Registered and logged in.', 'success')
			return redirect(url_for('grades.index'))
	return render_template('register.html', form=form)

@grades_bp.route('/login', methods=['GET', 'POST'])
def login():
	form = LoginForm()
	if form.validate_on_submit():
		user = User.query.filter_by(username=form.username.data).first()
		if user and user.check_password(form.password.data):
			login_user(user)
			flash('Logged in.', 'success')
			next_page = request.args.get('next')
			return redirect(next_page or url_for('grades.index'))
		flash('Invalid credentials.', 'danger')
	return render_template('login.html', form=form)

@grades_bp.route('/logout')
@login_required
def logout():
	logout_user()
	flash('Logged out.', 'info')
	return redirect(url_for('grades.index'))

