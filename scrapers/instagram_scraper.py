import instaloader
import time
import re
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from config import Config

class InstagramScraper:
    def __init__(self):
        self.loader = instaloader.Instaloader()
        self.username = Config.INSTAGRAM_USERNAME
        self.password = Config.INSTAGRAM_PASSWORD
        self.initialize_session()
    
    def initialize_session(self):
        """Initialize Instagram session"""
        try:
            if self.username and self.password:
                self.loader.login(self.username, self.password)
                print("Instagram session initialized successfully")
            else:
                print("Instagram credentials not provided - using public access only")
        except Exception as e:
            print(f"Error initializing Instagram session: {e}")
    
    def search_wizards_content(self, max_results: int = 100) -> List[Dict]:
        """Search for Washington Wizards related content on Instagram"""
        results = []
        
        # Search using different hashtags
        hashtags = [
            'washingtonwizards', 'wizards', 'dcwizards', 'washingtonbasketball',
            'kylekuzma', 'jordanpoole', 'deniavdija', 'wizardsfan', 'wizardsnation'
        ]
        
        for hashtag in hashtags:
            try:
                hashtag_obj = instaloader.Hashtag.from_name(self.loader.context, hashtag)
                posts = hashtag_obj.get_posts()
                
                count = 0
                for post in posts:
                    if count >= max_results // len(hashtags):
                        break
                    
                    post_data = self.process_instagram_post(post)
                    if post_data:
                        results.append(post_data)
                        count += 1
                    
                    time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"Error searching hashtag {hashtag}: {e}")
                continue
        
        return results
    
    def process_instagram_post(self, post) -> Optional[Dict]:
        """Process a single Instagram post"""
        try:
            # Get post content
            caption = post.caption.lower() if post.caption else ""
            
            # Check if content is Wizards-related
            keywords_found = self.find_wizards_keywords(caption)
            
            if not keywords_found:
                return None
            
            # Calculate relevance score
            relevance_score = self.calculate_relevance_score(caption, keywords_found, post)
            
            post_data = {
                'post_id': post.shortcode,
                'platform': 'instagram',
                'content': post.caption or "",
                'post_url': f"https://www.instagram.com/p/{post.shortcode}/",
                'likes_count': post.likes,
                'comments_count': post.comments,
                'shares_count': 0,  # Instagram doesn't provide share count
                'posted_at': post.date,
                'keywords_found': keywords_found,
                'relevance_score': relevance_score,
                'user_data': {
                    'username': post.owner_username,
                    'platform': 'instagram',
                    'display_name': post.owner_profile.full_name or post.owner_username,
                    'followers_count': post.owner_profile.followers,
                    'following_count': post.owner_profile.followees,
                    'post_count': post.owner_profile.mediacount,
                    'profile_url': f"https://www.instagram.com/{post.owner_username}/",
                    'is_verified': post.owner_profile.is_verified,
                    'engagement_score': self.calculate_user_engagement_score(post.owner_profile),
                    'last_activity': post.date,
                    'bio': post.owner_profile.biography or ""
                }
            }
            
            return post_data
            
        except Exception as e:
            print(f"Error processing Instagram post: {e}")
            return None
    
    def find_wizards_keywords(self, content: str) -> List[str]:
        """Find Washington Wizards related keywords in content"""
        keywords_found = []
        
        for keyword in Config.WIZARDS_KEYWORDS:
            if keyword.lower() in content:
                keywords_found.append(keyword)
        
        # Check for player names
        for player, variations in Config.PLAYERS.items():
            for variation in variations:
                if variation.lower() in content:
                    keywords_found.append(player)
                    break
        
        return list(set(keywords_found))  # Remove duplicates
    
    def calculate_relevance_score(self, content: str, keywords_found: List[str], post) -> float:
        """Calculate relevance score for an Instagram post"""
        score = 0.0
        
        # Base score from keywords
        score += len(keywords_found) * 0.3
        
        # Engagement boost
        total_engagement = post.likes + post.comments
        if total_engagement > 0:
            score += min(total_engagement / 100, 2.0)  # Cap at 2.0
        
        # Content quality indicators
        if any(word in content for word in ['game', 'highlight', 'score', 'win', 'loss']):
            score += 0.5
        
        if any(word in content for word in ['fan', 'love', 'support', 'team']):
            score += 0.3
        
        # Hashtag bonus
        hashtag_count = len(re.findall(r'#\w+', content))
        score += min(hashtag_count * 0.1, 0.5)
        
        # Video/photo bonus
        if post.is_video:
            score += 0.2
        
        return min(score, 5.0)  # Cap at 5.0
    
    def calculate_user_engagement_score(self, profile) -> float:
        """Calculate engagement score for an Instagram user"""
        followers = profile.followers
        
        if followers == 0:
            return 0.0
        
        # Score based on follower count
        if followers < 100:
            return 1.0
        elif followers < 1000:
            return 2.0
        elif followers < 10000:
            return 3.0
        elif followers < 100000:
            return 4.0
        else:
            return 5.0
    
    def get_user_posts(self, username: str, count: int = 20) -> List[Dict]:
        """Get recent posts from a specific Instagram user"""
        try:
            profile = instaloader.Profile.from_username(self.loader.context, username)
            posts = profile.get_posts()
            
            results = []
            count = 0
            
            for post in posts:
                if count >= 20:
                    break
                
                caption = post.caption.lower() if post.caption else ""
                keywords_found = self.find_wizards_keywords(caption)
                
                if keywords_found:
                    post_data = {
                        'post_id': post.shortcode,
                        'platform': 'instagram',
                        'content': post.caption or "",
                        'post_url': f"https://www.instagram.com/p/{post.shortcode}/",
                        'likes_count': post.likes,
                        'comments_count': post.comments,
                        'shares_count': 0,
                        'posted_at': post.date,
                        'keywords_found': keywords_found,
                        'relevance_score': self.calculate_relevance_score(caption, keywords_found, post)
                    }
                    results.append(post_data)
                
                count += 1
                time.sleep(0.5)  # Rate limiting
            
            return results
            
        except Exception as e:
            print(f"Error getting user posts for {username}: {e}")
            return []
