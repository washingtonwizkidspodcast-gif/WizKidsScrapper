import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Twitter/X API Configuration
    TWITTER_API_KEY = os.getenv('TWITTER_API_KEY')
    TWITTER_API_SECRET = os.getenv('TWITTER_API_SECRET')
    TWITTER_ACCESS_TOKEN = os.getenv('TWITTER_ACCESS_TOKEN')
    TWITTER_ACCESS_TOKEN_SECRET = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
    TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN')
    
    # Instagram Configuration
    INSTAGRAM_USERNAME = os.getenv('INSTAGRAM_USERNAME')
    INSTAGRAM_PASSWORD = os.getenv('INSTAGRAM_PASSWORD')
    
    # TikTok Configuration
    TIKTOK_USERNAME = os.getenv('TIKTOK_USERNAME')
    
    # App Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///wizards_fans.db')
    
    # Washington Wizards Keywords for filtering
    WIZARDS_KEYWORDS = [
        'washington wizards', 'wizards', 'dc wizards', 'washington basketball',
        'kyle kuzma', 'jordan poole', 'tyus jones', 'deni avdija', 'corey kispert',
        'bilal coulibaly', 'daniel gafford', 'delon wright', 'mike muscala',
        'capital one arena', 'wizards arena', 'wizards nation', 'dc basketball',
        'washington nba', 'wizards fan', 'wizards twitter', 'wizards instagram',
        'wizards tiktok', '#wizards', '#washingtonwizards', '#dcwizards',
        'wizards vs', 'wizards game', 'wizards highlights', 'wizards news'
    ]
    
    # Player names and variations
    PLAYERS = {
        'kyle kuzma': ['kuzma', 'kyle kuzma', 'kuz'],
        'jordan poole': ['poole', 'jordan poole', 'jp'],
        'tyus jones': ['tyus', 'tyus jones', 'tyusjones'],
        'deni avdija': ['deni', 'deni avdija', 'avdija'],
        'corey kispert': ['kispert', 'corey kispert', 'kispy'],
        'bilal coulibaly': ['bilal', 'bilal coulibaly', 'coulibaly'],
        'daniel gafford': ['gafford', 'daniel gafford', 'gaf'],
        'delon wright': ['delon', 'delon wright'],
        'mike muscala': ['muscala', 'mike muscala', 'muskie']
    }
