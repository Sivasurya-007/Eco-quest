from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
import sqlite3
import hashlib
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io
import os

app = Flask(__name__)
app.secret_key = 'eco_quest_secret_key'

# Database initialization
def init_db():
    conn = sqlite3.connect('eco_quest.db', timeout=10)  # Timeout prevents lock errors
    c = conn.cursor()
    
    # Check if database is already initialized
    try:
        c.execute('SELECT COUNT(*) FROM modules')
        count = c.fetchone()[0]
        if count >= 3:  # Database already has data, skip initialization
            # But still check for level column migration
            migrate_level_column(conn, c)
            conn.close()
            return
    except sqlite3.OperationalError:
        pass  # Tables don't exist yet, continue with initialization
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        points INTEGER DEFAULT 200,
        mission_completed BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Migrate level column for existing databases
    migrate_level_column(conn, c)
    
    # Modules table
    c.execute('''CREATE TABLE IF NOT EXISTS modules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT UNIQUE NOT NULL,
        description TEXT,
        content TEXT
    )''')
    
    # Questions table
    c.execute('''CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        module_id INTEGER,
        question TEXT NOT NULL,
        option_a TEXT NOT NULL,
        option_b TEXT NOT NULL,
        option_c TEXT NOT NULL,
        option_d TEXT NOT NULL,
        correct_answer TEXT NOT NULL,
        points INTEGER DEFAULT 10,
        FOREIGN KEY (module_id) REFERENCES modules (id)
    )''')
    
    # User progress table
    c.execute('''CREATE TABLE IF NOT EXISTS user_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        module_id INTEGER,
        completed BOOLEAN DEFAULT FALSE,
        score INTEGER DEFAULT 0,
        completed_at TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (module_id) REFERENCES modules (id)
    )''')
    
    # Badges table
    c.execute('''CREATE TABLE IF NOT EXISTS badges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        points_required INTEGER,
        icon TEXT
    )''')
    
    # User badges table
    c.execute('''CREATE TABLE IF NOT EXISTS user_badges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        badge_id INTEGER,
        earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (badge_id) REFERENCES badges (id)
    )''')
    
    # Insert default modules only if they don't exist
    modules = [
        ('Climate Change', 'Learn about global warming and climate impacts', 'Climate change refers to long-term shifts in global temperatures and weather patterns. Human activities are the main driver of climate change.'),
        ('Waste Management', 'Understand proper waste disposal and recycling', 'Proper waste management involves reducing, reusing, and recycling materials to minimize environmental impact.'),
        ('Renewable Energy', 'Explore sustainable energy sources', 'Renewable energy comes from natural sources that are constantly replenished, like solar, wind, and hydroelectric power.')
    ]
    
    for module in modules:
        try:
            c.execute('INSERT OR IGNORE INTO modules (title, description, content) VALUES (?, ?, ?)', module)
        except sqlite3.IntegrityError:
            pass  # Module already exists, skip
    
    # Insert default badges only if they don't exist
    badges = [
        ('Eco Starter', 'Complete your first module', 50, '🌱'),
        ('Climate Champion', 'Master climate change module', 100, '🌍'),
        ('Waste Warrior', 'Excel in waste management', 150, '♻️'),
        ('Energy Expert', 'Renewable energy specialist', 200, '⚡'),
        ('Eco Master', 'Complete all modules', 300, '🏆')
    ]
    
    for badge in badges:
        try:
            c.execute('INSERT OR IGNORE INTO badges (name, description, points_required, icon) VALUES (?, ?, ?, ?)', badge)
        except sqlite3.IntegrityError:
            pass  # Badge already exists, skip
    
    # Insert sample questions only if they don't exist
    questions = [
        (1, 'What is the main cause of climate change?', 'Natural disasters', 'Human activities', 'Solar radiation', 'Ocean currents', 'B'),
        (1, 'Which gas contributes most to global warming?', 'Oxygen', 'Nitrogen', 'Carbon dioxide', 'Hydrogen', 'C'),
        (2, 'What are the 3 Rs of waste management?', 'Read, Write, Recite', 'Reduce, Reuse, Recycle', 'Run, Rest, Repeat', 'Rise, Reach, Return', 'B'),
        (2, 'How long does plastic take to decompose?', '1 year', '10 years', '100 years', '450+ years', 'D'),
        (3, 'Which is NOT a renewable energy source?', 'Solar', 'Wind', 'Coal', 'Hydroelectric', 'C'),
        (3, 'What percentage of global energy comes from renewables?', '10%', '30%', '50%', '70%', 'B')
    ]
    
    for question in questions:
        try:
            c.execute('INSERT OR IGNORE INTO questions (module_id, question, option_a, option_b, option_c, option_d, correct_answer) VALUES (?, ?, ?, ?, ?, ?, ?)', question)
        except sqlite3.IntegrityError:
            pass  # Question already exists, skip
    
    conn.commit()
    conn.close()  # Always close connection to prevent locks

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def migrate_level_column(conn, c):
    """Check if level column exists and add it if missing"""
    # Get all columns in users table using PRAGMA
    c.execute('PRAGMA table_info(users)')
    columns = [column[1] for column in c.fetchall()]  # column[1] is the column name
    
    # If level column doesn't exist, add it
    if 'level' not in columns:
        c.execute('ALTER TABLE users ADD COLUMN level INTEGER DEFAULT 1')
        # Update existing users' levels based on their points
        c.execute('UPDATE users SET level = (points / 100) + 1')
        conn.commit()
        print("Level column added and updated for all users")

def get_db_connection():
    conn = sqlite3.connect('eco_quest.db', timeout=10)  # Added timeout to prevent locks
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)',
                        (username, email, hash_password(password), role))
            conn.commit()
            flash('Registration successful! Please login.')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists!')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?',
                           (username, hash_password(password))).fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials!')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    modules = conn.execute('SELECT DISTINCT id, title, description, content FROM modules ORDER BY id LIMIT 3').fetchall()
    
    # Get user progress
    progress = conn.execute('''
        SELECT m.id, m.title, COALESCE(up.completed, 0) as completed, COALESCE(up.score, 0) as score
        FROM modules m
        LEFT JOIN user_progress up ON m.id = up.module_id AND up.user_id = ?
    ''', (session['user_id'],)).fetchall()
    
    # Get user badges
    user_badges = conn.execute('''
        SELECT DISTINCT b.name, b.icon, b.description
        FROM badges b
        JOIN user_badges ub ON b.id = ub.badge_id
        WHERE ub.user_id = ?
        ORDER BY b.id
    ''', (session['user_id'],)).fetchall()
    
    conn.close()
    
    return render_template('dashboard.html', user=user, modules=modules, progress=progress, badges=user_badges)

@app.route('/module/<int:module_id>')
def module_detail(module_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    module = conn.execute('SELECT * FROM modules WHERE id = ?', (module_id,)).fetchone()
    conn.close()
    
    if not module:
        flash('Module not found!')
        return redirect(url_for('dashboard'))
    
    return render_template('module.html', module=module)

@app.route('/quiz/<int:module_id>')
def quiz(module_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    questions = conn.execute('SELECT * FROM questions WHERE module_id = ? ORDER BY id LIMIT 10', (module_id,)).fetchall()
    module = conn.execute('SELECT * FROM modules WHERE id = ?', (module_id,)).fetchone()
    conn.close()
    
    return render_template('quiz.html', questions=questions, module=module)

@app.route('/submit_quiz', methods=['POST'])
def submit_quiz():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    module_id = request.form.get('module_id')
    
    conn = get_db_connection()
    questions = conn.execute('SELECT * FROM questions WHERE module_id = ? ORDER BY id LIMIT 10', (module_id,)).fetchall()
    
    correct_count = 0
    for question in questions:
        answer = request.form.get(f'question_{question["id"]}')
        if answer == question['correct_answer']:
            correct_count += 1
    
    total = 10
    percentage = int((correct_count / total) * 100)
    points = 100 if percentage >= 80 else 0
    
    # Check if user already completed this module
    existing = conn.execute('SELECT score FROM user_progress WHERE user_id = ? AND module_id = ?', 
                           (session['user_id'], module_id)).fetchone()
    
    # Save or update progress
    if existing:
        conn.execute('UPDATE user_progress SET score = ?, completed_at = ? WHERE user_id = ? AND module_id = ?',
                    (correct_count, datetime.now(), session['user_id'], module_id))
    else:
        conn.execute('INSERT INTO user_progress (user_id, module_id, completed, score, completed_at) VALUES (?, ?, 1, ?, ?)',
                    (session['user_id'], module_id, correct_count, datetime.now()))
    
    # Update points and level only if passed
    if points > 0:
        user = conn.execute('SELECT points FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        new_points = user['points'] + points
        new_level = (new_points // 100) + 1
        
        conn.execute('UPDATE users SET points = ?, level = ? WHERE id = ?', (new_points, new_level, session['user_id']))
        
        # Check badges
        badges = conn.execute('''
            SELECT b.* FROM badges b
            WHERE b.points_required <= ? AND b.id NOT IN (
                SELECT badge_id FROM user_badges WHERE user_id = ?
            )
        ''', (new_points, session['user_id'])).fetchall()
        
        for badge in badges:
            conn.execute('INSERT INTO user_badges (user_id, badge_id) VALUES (?, ?)', (session['user_id'], badge['id']))
    
    conn.commit()
    conn.close()
    
    # Store result in session for result page
    session['quiz_result'] = {
        'correct': correct_count,
        'total': total,
        'percentage': percentage,
        'points': points,
        'passed': percentage >= 80
    }
    
    return redirect(url_for('quiz_result'))

@app.route('/leaderboard')
def leaderboard():
    conn = get_db_connection()
    top_users = conn.execute('''
        SELECT username, points FROM users 
        WHERE role = 'student' 
        ORDER BY points DESC LIMIT 10
    ''').fetchall()
    conn.close()
    
    return render_template('leaderboard.html', users=top_users)

@app.route('/quiz_result')
def quiz_result():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if 'quiz_result' not in session:
        return redirect(url_for('dashboard'))
    
    result = session.pop('quiz_result')
    return render_template('quiz_result.html', result=result)

@app.route('/admin')
def admin():
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Access denied!')
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    students = conn.execute('''
        SELECT u.id, u.username, u.points, COUNT(up.id) as modules_completed
        FROM users u
        LEFT JOIN user_progress up ON u.id = up.user_id AND up.completed = 1
        WHERE u.role = 'student'
        GROUP BY u.id
        ORDER BY u.points DESC
    ''').fetchall()
    
    modules = conn.execute('SELECT * FROM modules').fetchall()
    conn.close()
    
    return render_template('admin.html', students=students, modules=modules)

@app.route('/view_student/<int:student_id>')
def view_student(student_id):
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Access denied!')
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM users WHERE id = ? AND role = "student"', (student_id,)).fetchone()
    
    if not student:
        flash('Student not found!')
        conn.close()
        return redirect(url_for('admin'))
    
    badges = conn.execute('''
        SELECT b.name, b.icon, b.description
        FROM badges b
        JOIN user_badges ub ON b.id = ub.badge_id
        WHERE ub.user_id = ?
    ''', (student_id,)).fetchall()
    
    conn.close()
    
    return render_template('view_student.html', student=student, badges=badges)

@app.route('/add_question', methods=['POST'])
def add_question():
    if 'user_id' not in session or session['role'] != 'teacher':
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.json
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO questions (module_id, question, option_a, option_b, option_c, option_d, correct_answer, points)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (data['module_id'], data['question'], data['option_a'], data['option_b'], 
          data['option_c'], data['option_d'], data['correct_answer'], data['points']))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/missions')
def missions():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT mission_completed FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    
    # Simple single mission for demo
    mission = {
        'title': 'Plastic-Free Day Challenge',
        'description': 'Commit to avoiding single-use plastics for one day. Bring reusable bags, bottles, and containers.',
        'points': 100
    }
    
    return render_template('missions.html', mission=mission, completed=user['mission_completed'])

@app.route('/complete_mission', methods=['POST'])
def complete_mission():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    mission_proof = request.form.get('mission_proof', '').strip()
    
    if not mission_proof or len(mission_proof) < 20:
        flash('Please describe how you completed the mission (minimum 20 characters).')
        return redirect(url_for('missions'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT mission_completed, points FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    if not user['mission_completed']:
        new_points = user['points'] + 100
        new_level = (new_points // 100) + 1
        
        conn.execute('UPDATE users SET mission_completed = TRUE, points = ?, level = ? WHERE id = ?', 
                    (new_points, new_level, session['user_id']))
        
        available_badges = conn.execute('''
            SELECT b.* FROM badges b
            WHERE b.points_required <= ? AND b.id NOT IN (
                SELECT badge_id FROM user_badges WHERE user_id = ?
            )
        ''', (new_points, session['user_id'])).fetchall()
        
        for badge in available_badges:
            conn.execute('INSERT INTO user_badges (user_id, badge_id) VALUES (?, ?)', 
                        (session['user_id'], badge['id']))
        
        conn.commit()
        flash('Mission completed! You earned 100 points!')
        if available_badges:
            flash(f'New badge(s) earned: {len(available_badges)}')
    else:
        flash('Mission already completed!')
    
    conn.close()
    return redirect(url_for('missions'))

@app.route('/download_certificate')
def download_certificate():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT username, points FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    if user['points'] < 200:
        flash('You need at least 200 points to download a certificate!')
        conn.close()
        return redirect(url_for('dashboard'))
    
    # Deduct 200 points
    new_points = user['points'] - 200
    conn.execute('UPDATE users SET points = ? WHERE id = ?', (new_points, session['user_id']))
    conn.commit()
    conn.close()
    
    # Generate PDF certificate
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Draw border
    p.setStrokeColorRGB(0.18, 0.49, 0.2)
    p.setLineWidth(3)
    p.rect(50, 50, width-100, height-100)
    
    # Title
    p.setFillColorRGB(0.18, 0.49, 0.2)
    p.setFont("Helvetica-Bold", 28)
    p.drawCentredString(width/2, height-120, "EcoQuest")
    
    p.setFont("Helvetica-Bold", 22)
    p.drawCentredString(width/2, height-160, "Environmental Awareness Certificate")
    
    # Body
    p.setFillColorRGB(0, 0, 0)
    p.setFont("Helvetica", 16)
    p.drawCentredString(width/2, height-220, "This certificate is proudly presented to")
    
    p.setFont("Helvetica-Bold", 24)
    p.setFillColorRGB(0.18, 0.49, 0.2)
    p.drawCentredString(width/2, height-270, user['username'])
    
    p.setFillColorRGB(0, 0, 0)
    p.setFont("Helvetica", 14)
    p.drawCentredString(width/2, height-320, "for successfully completing environmental education modules")
    p.drawCentredString(width/2, height-345, "and demonstrating commitment to environmental conservation")
    
    # Points earned
    p.setFont("Helvetica-Bold", 16)
    p.setFillColorRGB(0.18, 0.49, 0.2)
    p.drawCentredString(width/2, height-400, f"Total Achievement Points: {user['points'] + 200}")
    
    # Date
    p.setFillColorRGB(0, 0, 0)
    p.setFont("Helvetica", 12)
    p.drawCentredString(width/2, height-480, f"Issued on: {datetime.now().strftime('%B %d, %Y')}")
    
    # Footer
    p.setFont("Helvetica-Oblique", 10)
    p.drawCentredString(width/2, 80, "EcoQuest Platform - Making Environmental Education Fun")
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    flash('Certificate downloaded! 200 points deducted from your account.')
    return send_file(buffer, as_attachment=True, download_name=f'{user["username"]}_EcoQuest_Certificate.pdf', mimetype='application/pdf')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)