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
