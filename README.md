# SnakyFix - AI-Powered Python Code Debugger

SnakyFix is an intelligent Python code debugging tool that uses AI to analyze your code, detect errors, provide detailed explanations, and generate visual flowcharts. Built with Flask and powered by Cohere AI.

## Features

- **Syntax Error Detection**: Instant detection of Python syntax errors and indentation issues
- **AI-Powered Debugging**: Get intelligent explanations and suggested fixes using Cohere AI
- **Visual Flowcharts**: Generate and download visual flowcharts from your Python code
- **Code History**: Save and revisit your debugging sessions (requires account)
- **Download Capabilities**: Export flowcharts as PNG or JPG images
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## Tech Stack

### Backend
- **Flask** - Web framework
- **Flask-SQLAlchemy** - Database ORM
- **Flask-Login** - User authentication
- **Cohere AI** - AI-powered code analysis
- **Matplotlib** - Flowchart image generation
- **AST** - Python code parsing

### Frontend
- **Bootstrap 5** - UI framework with dark theme
- **CodeMirror** - Code editor with syntax highlighting
- **Font Awesome** - Icons
- **Vanilla JavaScript** - Frontend interactions

### Database
- **SQLite** (development) / **PostgreSQL** (production)

## Prerequisites

Before running this project, make sure you have:

1. **Python 3.11+** installed
2. **VS Code** installed
3. **Git** installed
4. **Cohere API Key** (optional, but recommended for AI features)

## Setup Instructions for VS Code

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd snakyfix
```

### Step 2: Open in VS Code

```bash
code .
```

### Step 3: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install flask flask-sqlalchemy flask-login werkzeug psycopg2-binary cohere matplotlib email-validator gunicorn
```

### Step 5: Set Environment Variables

Create a `.env` file in the project root:

```bash
# Database (for development, SQLite is used by default)
DATABASE_URL=sqlite:///snakyfix.db

# Flask secret key (generate a secure random string)
SESSION_SECRET=your-secret-key-here

# Cohere AI API Key (optional but recommended)
COHERE_API_KEY=your-cohere-api-key-here
```

### Step 6: Initialize Database

```bash
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database created successfully!')"
```

### Step 7: Run the Application

```bash
python main.py
```

The application will be available at: `http://localhost:5000`

## Alternative Running Methods

### Using Flask CLI

```bash
export FLASK_APP=main.py
export FLASK_ENV=development
flask run --host=0.0.0.0 --port=5000
```

### Using Gunicorn (Production)

```bash
gunicorn --bind 0.0.0.0:5000 --reload main:app
```

## Project Structure

```
snakyfix/
├── app.py                 # Flask application setup
├── main.py               # Application entry point
├── models.py             # Database models
├── routes.py             # Application routes
├── ai_analysis.py        # AI-powered code analysis
├── code_analyzer.py      # Python code parsing
├── flowchart_generator.py # Visual flowchart creation
├── static/
│   ├── css/
│   │   └── style.css     # Custom styles
│   └── js/
│       └── main.js       # Frontend JavaScript
├── templates/
│   ├── base.html         # Base template
│   ├── home.html         # Homepage
│   ├── debug.html        # Main debugging page
│   └── auth/
│       ├── login.html    # Login page
│       └── register.html # Registration page
└── README.md

## How the Flowchart Download Feature Works

### 1. Code Analysis
When you paste valid Python code and click "Analyze Code", the application:
- Parses your code using Python's AST (Abstract Syntax Tree)
- Generates a step-by-step flowchart representation
- Creates visual elements for different code structures (functions, loops, conditionals)

### 2. Visual Flowchart Generation
The application creates beautiful flowcharts with:
- **Green circles** for start/end points
- **Blue rectangles** for process steps
- **Orange diamonds** for decision points (if statements)
- **Purple rectangles** for function definitions
- **Cyan circles** for loops
- **Arrows** connecting each step

### 3. Download Options
Once a flowchart is generated, you can download it in two formats:
- **PNG**: High-quality raster image (recommended for sharing)
- **JPG**: Compressed image format (smaller file size)

## Testing the Flowchart Feature

### Example Code to Test

```python
def calculate_grade(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    else:
        return "F"

# Test the function
student_score = 85
grade = calculate_grade(student_score)
print(f"Grade: {grade}")
```

### Steps to Test:
1. Go to the Debug page (`/debug`)
2. Paste the example code above
3. Click "Analyze Code"
4. Once analysis is complete, you'll see download buttons for PNG and JPG
5. Click either button to download your flowchart

## Features Overview

### ✅ Implemented Features
- **Syntax Error Detection**: Real-time Python syntax validation
- **AI-Powered Analysis**: Intelligent error explanations (requires Cohere API key)
- **Visual Flowchart Generation**: Automatic flowchart creation from valid code
- **PNG/JPG Downloads**: Export flowcharts as high-quality images
- **User Authentication**: Register/login system with secure password hashing
- **Code History**: Save and retrieve past debugging sessions
- **Responsive Design**: Works perfectly on desktop and mobile
- **Dark Theme**: Professional dark theme with syntax highlighting

### 🔧 AI Features (Optional)
The AI-powered debugging requires a Cohere API key. Without it:
- Syntax analysis still works perfectly
- Flowchart generation works normally
- You get basic error explanations instead of AI-powered ones

To enable AI features:
1. Get a free Cohere API key from [cohere.ai](https://cohere.ai)
2. Add it to your `.env` file as `COHERE_API_KEY=your-key-here`

## Troubleshooting

### Common Issues

**1. Database Errors**
```bash
# Recreate database if needed
python -c "from app import app, db; app.app_context().push(); db.drop_all(); db.create_all(); print('Database reset!')"
```

**2. Module Import Errors**
```bash
# Make sure you're in the correct directory and virtual environment is activated
pip install --upgrade flask flask-sqlalchemy matplotlib
```

**3. Port Already in Use**
```bash
# Use a different port
python main.py --port 5001
# Or kill the process using port 5000
lsof -ti:5000 | xargs kill -9
```

**4. Flowchart Download Not Working**
- Ensure matplotlib is properly installed: `pip install matplotlib`
- Check that the `/tmp` directory has write permissions
- Try refreshing the page and generating a new flowchart

## Development Notes

### VS Code Extensions (Recommended)
- Python extension by Microsoft
- Flask Snippets
- Bootstrap 5 Quick Snippets
- GitLens

### Running in Development Mode
```bash
# Enable debug mode with auto-reload
export FLASK_ENV=development
python main.py
```

### Database Management
```bash
# View database contents (SQLite)
sqlite3 snakyfix.db
.tables
.schema users
SELECT * FROM users;
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.
