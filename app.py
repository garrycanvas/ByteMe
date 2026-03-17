import sqlite3
import sqlite3
from flask import Flask, g, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Secret key is required for sessions (to keep users logged in) and flashing messages
app.secret_key = 'super_secret_skillswap_key_for_learning_only'
DATABASE = 'skillswap.db'

# --- DATABASE SETUP ---
def get_db():
    """Connect to the database or retrieve an existing connection."""
    # `g` is a special object from Flask used to store temporary data during a request
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        # This allows us to access columns by name (e.g., row['name'] instead of row[1])
        db.row_factory = sqlite3.Row 
    return db

@app.teardown_appcontext
def close_connection(exception):
    """Safely close the database connection after each request."""
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    """Create the users table in our database if it doesn't exist yet."""
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                skills_have TEXT,
                skills_want TEXT,
                rating REAL DEFAULT 0.0
            )
        ''')
        # STEP 7: Create a new table just to store ratings between users
        db.execute('''
            CREATE TABLE IF NOT EXISTS ratings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rater_id INTEGER NOT NULL,
                ratee_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                FOREIGN KEY (rater_id) REFERENCES users(id),
                FOREIGN KEY (ratee_id) REFERENCES users(id)
            )
        ''')
        # STEP 8: Create a messages table for communication
        db.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sender_id) REFERENCES users(id),
                FOREIGN KEY (receiver_id) REFERENCES users(id)
            )
        ''')
        db.commit()

# Automatically create the database file and table when app is loaded!
init_db()

# --- ROUTE 1: Home Page ---
@app.route('/')
def home():
    return render_template('index.html')

# --- ROUTE 2: Registration Page ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Get data from the form
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        # --- SAFETY 1: Input Validation ---
        if len(password) < 6:
            flash('Password must be at least 6 characters long.')
            return redirect(url_for('register'))
        
        # Hash the password for safety (NEVER store plain passwords!)
        hashed_password = generate_password_hash(password)
        
        db = get_db()
        try:
            db.execute(
                'INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
                (name, email, hashed_password)
            )
            db.commit()
            flash('Registration successful! Please log in.')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            # This happens if the email is already in the database
            flash('Email already registered.')
            
    # If it's a GET request, just show the form
    return render_template('register.html')

# --- ROUTE 3: Login Page ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        # Fetch the user with that email from the database
        user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        
        # Check if user exists AND the passwords match
        if user and check_password_hash(user['password'], password):
            # 'session' connects them to future pages!
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            flash('Logged in successfully!')
            return redirect(url_for('profile'))
        else:
            flash('Invalid email or password.')

    return render_template('login.html')

# --- ROUTE 4: Profile Page ---
@app.route('/profile', methods=['GET', 'POST'])
def profile():
    # Security check: Make sure they are logged in first!
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    user_id = session['user_id']
    
    if request.method == 'POST':
        # They submitted the form to update their skills
        skills_have = request.form.get('skills_have', '')
        skills_want = request.form.get('skills_want', '')
        
        # Update the database
        db.execute(
            'UPDATE users SET skills_have = ?, skills_want = ? WHERE id = ?',
            (skills_have, skills_want, user_id)
        )
        db.commit()
        flash('Profile updated successfully!')
        
    # --- BONUS AI FEATURE (Simulated) ---
    # Give "smart" recommendations based on what they want to learn
    user = db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    # Simple simulated recommendation engine (like a mini Knowledge Graph)
    skill_relations = {
        'python': ['Data Science', 'Flask', 'Django', 'Machine Learning'],
        'javascript': ['React', 'Node.js', 'HTML', 'CSS', 'Typescript'],
        'html': ['CSS', 'JavaScript', 'Web Design'],
        'guitar': ['Music Theory', 'Piano', 'Vocals'],
        'cooking': ['Baking', 'Knife Skills', 'Nutrition'],
        'math': ['Physics', 'Statistics', 'Computer Science'],
        'spanish': ['French', 'Translation', 'Travel Basics'],
        'react': ['JavaScript', 'Web Development', 'UI/UX Design']
    }
    
    recommendations = []
    if user['skills_want']:
        wanted = [s.strip().lower() for s in user['skills_want'].split(',')]
        for w in wanted:
            if w in skill_relations:
                # Add recommendations that the user doesn't already want or have
                for rec in skill_relations[w]:
                    if rec.lower() not in wanted and (not user['skills_have'] or rec.lower() not in user['skills_have'].lower()):
                        if rec not in recommendations:
                            recommendations.append(rec)
                            
    return render_template('profile.html', user=user, recommendations=recommendations)

# --- ROUTE 5: Matches Page (and Rating System) ---
@app.route('/matches', methods=['GET', 'POST'])
def matches():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    current_user_id = session['user_id']
    
    # ---------------------------------------------------------
    # STEP 7: Handle saving a rating if the user clicked "Rate"
    # ---------------------------------------------------------
    if request.method == 'POST':
        ratee_id = request.form.get('ratee_id')
        score = int(request.form.get('score'))
        
        # --- SAFETY 2: Logical Boundaries ---
        if str(ratee_id) == str(current_user_id):
            flash('Error: You cannot rate yourself!')
            return redirect(url_for('matches'))
            
        if score < 1 or score > 5:
            flash('Error: Invalid score!')
            return redirect(url_for('matches'))
            
        # 1. Save this specific rating
        db.execute('INSERT INTO ratings (rater_id, ratee_id, score) VALUES (?, ?, ?)',
                   (current_user_id, ratee_id, score))
        
        # 2. Calculate their new average rating
        result = db.execute('SELECT AVG(score) as avg_score FROM ratings WHERE ratee_id = ?', (ratee_id,)).fetchone()
        new_average = round(result['avg_score'], 1) if result['avg_score'] else 0.0
        
        # 3. Update their profile with the new average
        db.execute('UPDATE users SET rating = ? WHERE id = ?', (new_average, ratee_id))
        db.commit()
        
        flash('Rating saved successfully!')
        return redirect(url_for('matches'))
    
    # 1. Get the current user's data
    curr_user = db.execute('SELECT * FROM users WHERE id = ?', (current_user_id,)).fetchone()
    my_skills_have = curr_user['skills_have'] or ''
    my_skills_want = curr_user['skills_want'] or ''
    
    # Convert their comma-separated skills into neat Python lists (e.g. ['Python', 'Math'])
    my_have_list = [skill.strip().lower() for skill in my_skills_have.split(',')] if my_skills_have else []
    my_want_list = [skill.strip().lower() for skill in my_skills_want.split(',')] if my_skills_want else []

    # 2. Get EVERYONE ELSE from the database
    other_users = db.execute('SELECT * FROM users WHERE id != ?', (current_user_id,)).fetchall()
    
    match_results = []
    
    # 3. Simple Matching Logic
    for other in other_users:
        their_have = other['skills_have'] or ''
        their_want = other['skills_want'] or ''
        
        their_have_list = [s.strip().lower() for s in their_have.split(',')] if their_have else []
        their_want_list = [s.strip().lower() for s in their_want.split(',')] if their_want else []
        
        # Check if they have what I want
        can_teach_me = any(skill in their_have_list for skill in my_want_list)
        # Check if they want what I have
        can_learn_from_me = any(skill in their_want_list for skill in my_have_list)
        
        # If either is true, it's a match!
        if can_teach_me or can_learn_from_me:
            match_results.append({
                'id': other['id'],                 # Needed to know who we are rating
                'name': other['name'],
                'skills_have': other['skills_have'],
                'skills_want': other['skills_want'],
                'rating': other['rating'],         # Needed to show their current 1-5 stars
                'can_teach_me': can_teach_me,
                'can_learn_from_me': can_learn_from_me
            })

    return render_template('matches.html', matches=match_results)

# --- ROUTE 6: Logout ---
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('home'))

# --- ROUTE 7: Messages (Inbox & Sending) ---
@app.route('/messages', methods=['GET', 'POST'])
def messages():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    current_user_id = session['user_id']
    
    # Handle SENDING a new message
    if request.method == 'POST':
        receiver_id = request.form.get('receiver_id')
        content = request.form.get('content')
        
        # --- SAFETY 3: Logical Boundaries II ---
        if not receiver_id:
            flash('Error: Must select a user to message.')
            return redirect(url_for('messages'))
            
        if str(receiver_id) == str(current_user_id):
            flash('Error: You cannot message yourself.')
            return redirect(url_for('messages'))
            
        if not content or len(content.strip()) == 0:
            flash('Error: Message cannot be empty.')
            return redirect(url_for('messages'))
        
        # Also let's prevent crazy long messages
        if len(content) > 1000:
            flash('Error: Message is too long (limit 1000 chars).')
            return redirect(url_for('messages'))
        
        db.execute('INSERT INTO messages (sender_id, receiver_id, content) VALUES (?, ?, ?)',
                   (current_user_id, receiver_id, content))
        db.commit()
        flash('Message sent successfully!')
        return redirect(url_for('messages'))
        
    # Get Inbox (received messages)
    inbox = db.execute('''
        SELECT messages.*, users.name as sender_name 
        FROM messages 
        JOIN users ON messages.sender_id = users.id 
        WHERE receiver_id = ?
        ORDER BY timestamp DESC
    ''', (current_user_id,)).fetchall()
    
    # Get Sent messages
    sent = db.execute('''
        SELECT messages.*, users.name as receiver_name 
        FROM messages 
        JOIN users ON messages.receiver_id = users.id 
        WHERE sender_id = ?
        ORDER BY timestamp DESC
    ''', (current_user_id,)).fetchall()
    
    # List of users to select from to send new message
    other_users = db.execute('SELECT id, name FROM users WHERE id != ?', (current_user_id,)).fetchall()
    
    return render_template('messages.html', inbox=inbox, sent=sent, other_users=other_users)



if __name__ == '__main__':
    # For production deployment
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
