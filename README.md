# 🚀 AI Career Connect

Welcome to **AI Career Connect**! This is an AI-powered career guidance platform designed to help you analyze your skills, recommend career roadmaps, generate interview questions, and chat with an AI Career Counselor. It also includes voice capabilities (Speech-to-Text and Text-to-Speech) and a beautiful dynamic dashboard.

This guide is designed for beginners. We explain everything from the folder structure to running and pushing the code.

---

## 📂 Understanding the Folders (Why Each Folder Exists)

Here is a visual tree of the project. Underneath, we explain the purpose of each folder:

```
AICareerConnect/
├── app/                      # 🌟 The core application folder
│   ├── __init__.py           # Prepares/configures the app (App Factory)
│   ├── config.py             # Config settings (port, database name, keys)
│   ├── extensions.py         # Set up database, login systems, etc.
│   ├── models/               # 🗄️ Database Tables (SQLAlchemy)
│   ├── routes/               # 🛣️ URL path definitions (endpoints)
│   ├── services/             # 🧠 Brains of the application (Mistral, Speech, calculations)
│   ├── static/               # 🎨 Styles & Frontend Scripts (CSS, JS, Images)
│   ├── templates/            # 📝 Webpage layouts (HTML with Jinja2 placeholders)
│   └── utils/                # 🛠️ Helper code and decorators
├── instance/                 # 📂 Where local databases live at runtime
├── migrations/               # 🔄 Track changes to your database schema over time
├── tests/                    # 🧪 Automated checks to test if code is working
├── run.py                    # 🟢 The main green button file to start your app
├── requirements.txt          # 📦 List of libraries required by this project
└── .gitignore                # 🙈 Tells Git which files to ignore (like database, passwords)
```

### Detailed Explanations:
1. **`app/`**: This is the main python package. All of the core application code is located here.
2. **`app/__init__.py`**: Contains the **App Factory** pattern. It initializes all components and sets up the Flask application context.
3. **`app/config.py`**: Reads your `.env` file to set configuration settings like whether debug mode is enabled, what model of Mistral to use, and where the database is.
4. **`app/extensions.py`**: Declares shared extension singletons like the Database object (`db`) and the Login manager (`login_manager`). This prevents circular imports in Python.
5. **`app/models/`**: Defines your database tables. In Flask/SQLAlchemy, database tables are represented by Python classes called "models".
   - `user.py`: Stores usernames, emails, and secure password hashes.
   - `career.py`: Stores user skill levels and career profiles.
   - `conversation.py`: Stores AI chat logs for persistence.
6. **`app/routes/`**: Defines the webpages and APIs. These are divided using **Blueprints** so they are easy to manage:
   - `auth.py`: Handles register, login, and logout.
   - `dashboard.py`: Renders the dashboard and provides data for graphs.
   - `ai_chat.py`: Handles AI chatting.
   - `speech.py`: Audio processing endpoints.
7. **`app/services/`**: Houses all external integrations and logic.
   - `mistral_service.py`: Calls the Mistral AI API with specialized prompt engineering.
   - `speech_service.py`: Transcribes microphone audio or speaks text back.
   - `career_service.py`: Runs math matching algorithms for skills gaps.
   - `dashboard_service.py`: Aggregates usage data into nice statistics.
8. **`app/templates/`**: Contains HTML pages with **Jinja2** variables (like `{{ current_user.username }}`) to build pages dynamically on the server.
9. **`app/static/`**: Holds client-side files served to the browser:
   - `css/`: The styling of our application.
   - `js/`: Frontend actions (drawing charts, recording microphone audio, sending chat bubbles dynamically).
10. **`instance/`**: Contains the actual SQLite database file. This folder is ignored in Git so we don't accidentally share personal database files.
11. **`tests/`**: Contains simple test cases to verify page loading, auth checking, and database operations.

---

## 🛠️ How to Set Up & Run (Step-by-Step for Beginners)

### 1. Set Up your Virtual Environment
Virtual environments keep project dependencies separate.
```powershell
# Open terminal inside AICareerConnect directory and run:
python -m venv venv

# Activate it (Windows):
venv\Scripts\activate

# Activate it (macOS/Linux):
source venv/bin/activate
```

### 2. Install Required Packages
```powershell
pip install -r requirements.txt
```

### 3. Create your Configuration File
Copy the example environment variable file to `.env`:
```powershell
copy .env.example .env
```
Open `.env` and fill in your **`MISTRAL_API_KEY`**.

### 4. Run the App!
Start the server locally:
```powershell
python run.py
```
Open **http://127.0.0.1:5000** in your browser!

---

## 🚀 Pushing Code to GitHub

To store this code in your remote repository, execute the following commands in your terminal:

```powershell
# 1. Initialize git
git init

# 2. Add all files to staging (except those ignored in .gitignore)
git add .

# 3. Commit the code with a message
git commit -m "Initial Scaffolding: AI Career Connect Flask structure"

# 4. Set the main branch
git branch -M main

# 5. Link local repo to your GitHub URL
git remote add origin https://github.com/nnavyasri667-debug/AICareerConnect.git

# 6. Push code to main branch (use -u on the first push)
git push -u origin main
```
