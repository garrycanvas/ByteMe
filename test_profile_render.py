import app

with app.app.app_context():
    with app.app.test_client() as c:
        with c.session_transaction() as sess:
            db = app.get_db()
            user = db.execute('SELECT * FROM users LIMIT 1').fetchone()
            if not user:
                db.execute('INSERT INTO users (name,email,password) VALUES (?,?,?)', ('Test', 'test@example.com', 'x'))
                db.commit()
                user = db.execute('SELECT * FROM users LIMIT 1').fetchone()
            sess['user_id'] = user['id']
            sess['user_name'] = user['name']
        db = app.get_db()
        db.execute('UPDATE users SET skills_want = ? WHERE id = ?', ('python', user['id']))
        db.commit()
        r = c.get('/profile')
        print('status', r.status_code)
        html = r.get_data(as_text=True)
        print('AI section present:', 'AI Skill Recommender' in html)
        print('skills_want input present:', 'name="skills_want"' in html)
