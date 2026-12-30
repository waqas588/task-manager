import os
import sqlite3
from datetime import datetime, timezone
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-secret-before-production')
DATABASE = os.environ.get('DATABASE_PATH', '/data/tasks.db')


def get_db():
    os.makedirs(os.path.dirname(DATABASE) or '.', exist_ok=True)
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            completed INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )''')
        db.commit()


@app.get('/')
def index():
    status = request.args.get('status', 'all')
    search = request.args.get('q', '').strip()
    query = 'SELECT * FROM tasks WHERE 1=1'
    params = []
    if status == 'active':
        query += ' AND completed = 0'
    elif status == 'completed':
        query += ' AND completed = 1'
    if search:
        query += ' AND (title LIKE ? OR description LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])
    query += ' ORDER BY completed ASC, created_at DESC'
    with get_db() as db:
        tasks = db.execute(query, params).fetchall()
        stats = db.execute('''SELECT COUNT(*) total,
            SUM(CASE WHEN completed=0 THEN 1 ELSE 0 END) active,
            SUM(CASE WHEN completed=1 THEN 1 ELSE 0 END) completed FROM tasks''').fetchone()
    return render_template('index.html', tasks=tasks, stats=stats, status=status, search=search)


@app.post('/tasks')
def add_task():
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    if not title:
        flash('Please enter a task title.', 'error')
        return redirect(url_for('index'))
    now = datetime.now(timezone.utc).isoformat()
    with get_db() as db:
        db.execute('INSERT INTO tasks (title, description, created_at, updated_at) VALUES (?, ?, ?, ?)',
                   (title[:160], description[:1000], now, now))
        db.commit()
    flash('Task added successfully.', 'success')
    return redirect(url_for('index'))


@app.post('/tasks/<int:task_id>/toggle')
def toggle_task(task_id):
    now = datetime.now(timezone.utc).isoformat()
    with get_db() as db:
        db.execute('UPDATE tasks SET completed = CASE completed WHEN 1 THEN 0 ELSE 1 END, updated_at=? WHERE id=?',
                   (now, task_id))
        db.commit()
    return redirect(request.referrer or url_for('index'))


@app.post('/tasks/<int:task_id>/edit')
def edit_task(task_id):
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    if not title:
        flash('Task title cannot be empty.', 'error')
        return redirect(url_for('index'))
    with get_db() as db:
        db.execute('UPDATE tasks SET title=?, description=?, updated_at=? WHERE id=?',
                   (title[:160], description[:1000], datetime.now(timezone.utc).isoformat(), task_id))
        db.commit()
    flash('Task updated.', 'success')
    return redirect(url_for('index'))


@app.post('/tasks/<int:task_id>/delete')
def delete_task(task_id):
    with get_db() as db:
        db.execute('DELETE FROM tasks WHERE id=?', (task_id,))
        db.commit()
    flash('Task deleted.', 'success')
    return redirect(request.referrer or url_for('index'))


@app.get('/health')
def health():
    try:
        with get_db() as db:
            db.execute('SELECT 1').fetchone()
        return jsonify(status='ok', database='connected'), 200
    except sqlite3.Error:
        return jsonify(status='error', database='unavailable'), 503


@app.get('/api/tasks')
def api_tasks():
    with get_db() as db:
        rows = db.execute('SELECT * FROM tasks ORDER BY created_at DESC').fetchall()
    return jsonify([dict(row) for row in rows])


init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
