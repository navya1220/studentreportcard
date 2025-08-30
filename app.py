# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Define the Student class
class Student:
    def __init__(self, id, name):
        self.id = id
        self.name = name
        self.subjects = {}
    
    def add_subject(self, subject, score):
        try:
            score = float(score)
            if score < 0 or score > 100:
                return False, "Score must be between 0 and 100"
            self.subjects[subject] = score
            return True, "Subject added successfully"
        except ValueError:
            return False, "Score must be a number"
    
    def calculate_average(self):
        if not self.subjects:
            return 0
        return sum(self.subjects.values()) / len(self.subjects)
    
    def get_grade(self):
        average = self.calculate_average()
        if average >= 90:
            return "A"
        elif average >= 80:
            return "B"
        elif average >= 70:
            return "C"
        elif average >= 60:
            return "D"
        else:
            return "F"
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'subjects': self.subjects
        }
    
    @classmethod
    def from_dict(cls, data):
        student = cls(data['id'], data['name'])
        student.subjects = data.get('subjects', {})
        return student

# Define the GradeManager class
class GradeManager:
    def __init__(self):
        self.students = []
        self.next_id = 1
        self.load_from_file()
    
    def add_student(self, name, subjects):
        student = Student(self.next_id, name)
        self.next_id += 1
        
        for subject, score in subjects.items():
            if score:  # Only add if score is provided
                success, message = student.add_subject(subject, score)
                if not success:
                    return None, message
        
        self.students.append(student)
        return student, "Student added successfully"
    
    def get_student(self, id):
        for student in self.students:
            if student.id == id:
                return student
        return None
    
    def update_scores(self, id, subjects):
        student = self.get_student(id)
        if not student:
            return False, "Student not found"
        
        for subject, score in subjects.items():
            if score:  # Only update if score is provided
                success, message = student.add_subject(subject, score)
                if not success:
                    return False, message
        
        return True, "Scores updated successfully"
    
    def delete_student(self, id):
        student = self.get_student(id)
        if student:
            self.students.remove(student)
            return True, "Student deleted successfully"
        return False, "Student not found"
    
    def save_to_file(self):
        data = {
            'students': [student.to_dict() for student in self.students],
            'next_id': self.next_id
        }
        with open('grades.json', 'w') as f:
            json.dump(data, f, indent=4)
    
    def load_from_file(self):
        if os.path.exists('grades.json'):
            try:
                with open('grades.json', 'r') as f:
                    data = json.load(f)
                    self.students = [Student.from_dict(student_data) for student_data in data.get('students', [])]
                    self.next_id = data.get('next_id', 1)
            except (json.JSONDecodeError, FileNotFoundError):
                self.students = []
                self.next_id = 1

# Initialize the grade manager
grade_manager = GradeManager()

# Routes
@app.route('/')
def index():
    return render_template('index.html', students=grade_manager.students)

@app.route('/add_student', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form.get('name')
        subjects = {
            'Math': request.form.get('math'),
            'Science': request.form.get('science'),
            'English': request.form.get('english'),
            'History': request.form.get('history')
        }
        
        if not name:
            flash('Name is required', 'error')
            return render_template('add_student.html')
        
        student, message = grade_manager.add_student(name, subjects)
        if student:
            grade_manager.save_to_file()
            flash(message, 'success')
            return redirect(url_for('index'))
        else:
            flash(message, 'error')
    
    return render_template('add_student.html')

@app.route('/update_scores/<int:id>', methods=['GET', 'POST'])
def update_scores(id):
    student = grade_manager.get_student(id)
    if not student:
        flash('Student not found', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        subjects = {
            'Math': request.form.get('math'),
            'Science': request.form.get('science'),
            'English': request.form.get('english'),
            'History': request.form.get('history')
        }
        
        success, message = grade_manager.update_scores(id, subjects)
        if success:
            grade_manager.save_to_file()
            flash(message, 'success')
            return redirect(url_for('view_report', id=id))
        else:
            flash(message, 'error')
    
    return render_template('update_scores.html', student=student)

@app.route('/view_report/<int:id>')
def view_report(id):
    student = grade_manager.get_student(id)
    if not student:
        flash('Student not found', 'error')
        return redirect(url_for('index'))
    
    return render_template('view_report.html', student=student)

@app.route('/delete_student/<int:id>')
def delete_student(id):
    success, message = grade_manager.delete_student(id)
    if success:
        grade_manager.save_to_file()
        flash(message, 'success')
    else:
        flash(message, 'error')
    
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)