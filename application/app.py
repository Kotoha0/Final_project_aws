import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename

# Flask app configuration
app = Flask(__name__)

# Directory to store uploaded files
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the uploads directory exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Initialize the database
def init_db():
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'Ongoing',
            file_path TEXT
        )
    ''')
    conn.commit()
    conn.close()

# Call the init_db function when the application starts
init_db()

# Home page: List all tasks
@app.route('/')
def home():
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('SELECT * FROM tasks')
    tasks = c.fetchall()
    conn.close()
    return render_template('home.html', tasks=tasks)

# Add Task page
@app.route('/add', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        file = request.files['file']

        # Check if a file was uploaded
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)  # Save the file to the uploads folder
        else:
            file_path = None

        # Save task details to the database
        conn = sqlite3.connect('tasks.db')
        c = conn.cursor()
        c.execute('INSERT INTO tasks (title, description, status, file_path) VALUES (?, ?, ?, ?)', 
                  (title, description, 'Ongoing', file_path))
        conn.commit()
        conn.close()
        return redirect(url_for('home'))
    return render_template('add_task.html')

# Edit Task page
@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()

    if request.method == 'POST':
        # Get updated values from the form
        title = request.form['title']
        description = request.form['description']
        status = request.form['status']
        file = request.files['file']

        # Check if a new file is uploaded
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)  # Save the new file
        else:
            # Keep the existing file_path if no new file is uploaded
            c.execute('SELECT file_path FROM tasks WHERE id = ?', (task_id,))
            file_path = c.fetchone()[0]

        # Update the task in the database
        c.execute('UPDATE tasks SET title = ?, description = ?, status = ?, file_path = ? WHERE id = ?', 
                  (title, description, status, file_path, task_id))
        conn.commit()
        conn.close()
        return redirect(url_for('home'))

    # Fetch the current task details for the GET request
    c.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    task = c.fetchone()
    conn.close()
    return render_template('edit_task.html', task=task)

# Delete Task
@app.route('/delete/<int:task_id>')
def delete_task(task_id):
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    # Delete the task from the database
    c.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

# Serve uploaded files
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Run the application
if __name__ == '__main__':
    app.run(debug=True)