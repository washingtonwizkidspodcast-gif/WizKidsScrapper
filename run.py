#!/usr/bin/env python3
"""
Wiz Connect - Washington Wizards Fan Finder
Startup script for the application
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)

def install_dependencies():
    """Install required dependencies"""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)

def check_chrome():
    """Check if Chrome is installed"""
    try:
        # Try to find Chrome executable
        chrome_paths = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",  # macOS
            "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",  # Windows
            "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",  # Windows 32-bit
            "/usr/bin/google-chrome",  # Linux
            "/usr/bin/chromium-browser",  # Linux Chromium
        ]
        
        for path in chrome_paths:
            if os.path.exists(path):
                print("Chrome browser found!")
                return True
        
        print("Warning: Chrome browser not found. TikTok scraping may not work properly.")
        print("Please install Google Chrome for full functionality.")
        return False
        
    except Exception as e:
        print(f"Error checking Chrome installation: {e}")
        return False

def setup_environment():
    """Set up environment variables"""
    env_file = Path(".env")
    if not env_file.exists():
        print("Creating .env file...")
        env_content = """# Social Media API Keys
TWITTER_API_KEY=your_twitter_api_key
TWITTER_API_SECRET=your_twitter_api_secret
TWITTER_ACCESS_TOKEN=your_twitter_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_twitter_access_token_secret
TWITTER_BEARER_TOKEN=your_twitter_bearer_token

# Instagram (Note: Instagram API has restrictions, we'll use web scraping)
INSTAGRAM_USERNAME=your_instagram_username
INSTAGRAM_PASSWORD=your_instagram_password

# TikTok (Note: TikTok API has restrictions, we'll use web scraping)
TIKTOK_USERNAME=your_tiktok_username

# App Configuration
SECRET_KEY=your_flask_secret_key
DATABASE_URL=sqlite:///wizards_fans.db
"""
        with open(".env", "w") as f:
            f.write(env_content)
        print("Created .env file. Please edit it with your API keys.")
    else:
        print(".env file already exists.")

def initialize_database():
    """Initialize the database"""
    print("Initializing database...")
    try:
        from database import Database
        db = Database()
        print("Database initialized successfully!")
    except Exception as e:
        print(f"Error initializing database: {e}")
        sys.exit(1)

def start_application():
    """Start the Flask application"""
    print("Starting Wiz Connect...")
    print("=" * 50)
    print("Washington Wizards Fan Finder")
    print("=" * 50)
    print("Web interface will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop the application")
    print("=" * 50)
    
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\nApplication stopped by user.")
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)

def main():
    """Main function"""
    print("Wiz Connect - Washington Wizards Fan Finder")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Check Chrome installation
    check_chrome()
    
    # Setup environment
    setup_environment()
    
    # Initialize database
    initialize_database()
    
    # Start application
    start_application()

if __name__ == "__main__":
    main()
