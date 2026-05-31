# SkillSwap 1.0

A Flask-based skill exchange platform where users can register, create profiles with their skills, find matches, and exchange messages.

## Features

- User registration and authentication.
- Profile management with skills.
- AI-powered skill recommendations.
- Skill matching system.
- Messaging between users.
- Rating system for matches.

## Local Development

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python app.py
   ```

3. Open your browser to `http://localhost:5000`

## Deployment

### Option 1: Railway (Recommended)

1. Create a Railway account at https://railway.app
2. Connect your GitHub repository.
3. Railway will automatically detect Flask and deploy.
4. Your app will be live at a Railway URL.

### Option 2: Render

1. Create a Render account at https://render.com
2. Connect your GitHub repository.
3. Choose "Web Service" and select your repo.
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `python app.py`
6. Deploy.

### Option 3: Heroku

1. Create a Heroku account at https://heroku.com
2. Install Heroku CLI.
3. Login: `heroku login`
4. Create app: `heroku create your-app-name`
5. Push to Heroku: `git push heroku main`

## Technologies Used

- Flask 3.1.3
- SQLite database
- Bootstrap 5.3.3
- Custom CSS styling
- Jinja2 templating
