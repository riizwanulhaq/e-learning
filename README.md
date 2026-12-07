# Adaptive E-Learning Platform

AI based learning platform for online courses, assignments and quizzes, with adaptive learning and student performance tracking.

## How it works

Students enrol in courses and work through lessons in order. Assignments are submitted in the platform and graded by instructors, and quizzes are graded automatically when submitted. Each graded quiz and assignment updates a per-topic mastery record for the student.

The adaptive engine reads those mastery records to recommend the next lesson at a suitable difficulty, focus review on weaker topics, and flag students whose scores, mastery and completion suggest they may need support. The dashboard brings progress, quiz and assignment averages, mastery, the study plan and the risk signal together in one place.

## Tech used

- Python and Django
- SQLite for the database
- HTML, CSS and JavaScript for the templates and frontend
- scikit-learn and NumPy in the adaptive engine, with a pure-Python fallback when scikit-learn is not installed

## How to run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the home page, http://127.0.0.1:8000/courses/ for courses and http://127.0.0.1:8000/dashboard/ after signing in for performance tracking.

Run the tests with:

```bash
python manage.py test
```

