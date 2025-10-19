import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional

class Database:
    def __init__(self, db_path: str = "wizards_fans.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table to store found fans
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                platform TEXT NOT NULL,
                display_name TEXT,
                bio TEXT,
                followers_count INTEGER,
                following_count INTEGER,
                post_count INTEGER,
                profile_url TEXT,
                is_verified BOOLEAN DEFAULT FALSE,
                engagement_score REAL DEFAULT 0.0,
                last_activity TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Posts table to store relevant posts
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                post_id TEXT UNIQUE NOT NULL,
                platform TEXT NOT NULL,
                content TEXT NOT NULL,
                post_url TEXT,
                likes_count INTEGER DEFAULT 0,
                comments_count INTEGER DEFAULT 0,
                shares_count INTEGER DEFAULT 0,
                posted_at TIMESTAMP,
                keywords_found TEXT,  -- JSON array of matched keywords
                relevance_score REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Search history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                search_term TEXT NOT NULL,
                results_count INTEGER DEFAULT 0,
                search_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, user_data: Dict) -> int:
        """Add a new user to the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO users 
                (username, platform, display_name, bio, followers_count, 
                 following_count, post_count, profile_url, is_verified, 
                 engagement_score, last_activity)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_data.get('username'),
                user_data.get('platform'),
                user_data.get('display_name'),
                user_data.get('bio'),
                user_data.get('followers_count'),
                user_data.get('following_count'),
                user_data.get('post_count'),
                user_data.get('profile_url'),
                user_data.get('is_verified', False),
                user_data.get('engagement_score', 0.0),
                user_data.get('last_activity')
            ))
            
            user_id = cursor.lastrowid
            conn.commit()
            return user_id
            
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return None
        finally:
            conn.close()
    
    def add_post(self, post_data: Dict) -> int:
        """Add a new post to the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO posts 
                (user_id, post_id, platform, content, post_url, 
                 likes_count, comments_count, shares_count, posted_at, 
                 keywords_found, relevance_score)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                post_data.get('user_id'),
                post_data.get('post_id'),
                post_data.get('platform'),
                post_data.get('content'),
                post_data.get('post_url'),
                post_data.get('likes_count', 0),
                post_data.get('comments_count', 0),
                post_data.get('shares_count', 0),
                post_data.get('posted_at'),
                json.dumps(post_data.get('keywords_found', [])),
                post_data.get('relevance_score', 0.0)
            ))
            
            post_id = cursor.lastrowid
            conn.commit()
            return post_id
            
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return None
        finally:
            conn.close()
    
    def get_users_by_platform(self, platform: str, limit: int = 100) -> List[Dict]:
        """Get users from a specific platform"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM users WHERE platform = ? 
            ORDER BY engagement_score DESC, followers_count DESC 
            LIMIT ?
        ''', (platform, limit))
        
        columns = [description[0] for description in cursor.description]
        users = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return users
    
    def get_top_fans(self, limit: int = 50) -> List[Dict]:
        """Get top fans based on engagement score and follower count"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM users 
            ORDER BY engagement_score DESC, followers_count DESC 
            LIMIT ?
        ''', (limit,))
        
        columns = [description[0] for description in cursor.description]
        users = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return users
    
    def get_user_posts(self, user_id: int) -> List[Dict]:
        """Get posts from a specific user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM posts WHERE user_id = ? 
            ORDER BY posted_at DESC
        ''', (user_id,))
        
        columns = [description[0] for description in cursor.description]
        posts = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        # Parse keywords_found JSON
        for post in posts:
            if post['keywords_found']:
                post['keywords_found'] = json.loads(post['keywords_found'])
        
        conn.close()
        return posts
    
    def log_search(self, platform: str, search_term: str, results_count: int):
        """Log a search operation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO search_history (platform, search_term, results_count)
            VALUES (?, ?, ?)
        ''', (platform, search_term, results_count))
        
        conn.commit()
        conn.close()
    
    def get_search_stats(self) -> Dict:
        """Get search statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total users by platform
        cursor.execute('''
            SELECT platform, COUNT(*) as count FROM users GROUP BY platform
        ''')
        platform_stats = dict(cursor.fetchall())
        
        # Total posts
        cursor.execute('SELECT COUNT(*) FROM posts')
        total_posts = cursor.fetchone()[0]
        
        # Recent searches
        cursor.execute('''
            SELECT * FROM search_history ORDER BY search_date DESC LIMIT 10
        ''')
        columns = [description[0] for description in cursor.description]
        recent_searches = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'platform_stats': platform_stats,
            'total_posts': total_posts,
            'recent_searches': recent_searches
        }
