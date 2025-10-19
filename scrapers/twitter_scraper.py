import tweepy
import time
import re
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from config import Config

class TwitterScraper:
    def __init__(self):
        self.api_key = Config.TWITTER_API_KEY
        self.api_secret = Config.TWITTER_API_SECRET
        self.access_token = Config.TWITTER_ACCESS_TOKEN
        self.access_token_secret = Config.TWITTER_ACCESS_TOKEN_SECRET
        self.bearer_token = Config.TWITTER_BEARER_TOKEN
        
        # Initialize API clients
        self.client = None
        self.api = None
        self.initialize_api()
    
    def initialize_api(self):
        """Initialize Twitter API clients"""
        try:
            # V2 API client for tweets
            self.client = tweepy.Client(
                bearer_token=self.bearer_token,
                consumer_key=self.api_key,
                consumer_secret=self.api_secret,
                access_token=self.access_token,
                access_token_secret=self.access_token_secret,
                wait_on_rate_limit=True
            )
            
            # V1 API client for user data
            auth = tweepy.OAuth1UserHandler(
                self.api_key, self.api_secret,
                self.access_token, self.access_token_secret
            )
            self.api = tweepy.API(auth, wait_on_rate_limit=True)
            
            print("Twitter API initialized successfully")
            
        except Exception as e:
            print(f"Error initializing Twitter API: {e}")
    
    def search_wizards_content(self, max_results: int = 100) -> List[Dict]:
        """Search for Washington Wizards related content"""
        if not self.client:
            print("Twitter API not initialized")
            return []
        
        results = []
        
        # Search queries for different types of content
        search_queries = [
            "washington wizards OR wizards OR dc wizards",
            "kyle kuzma OR jordan poole OR deni avdija",
            "capital one arena OR wizards arena",
            "#wizards OR #washingtonwizards OR #dcwizards",
            "wizards fan OR wizards nation"
        ]
        
        for query in search_queries:
            try:
                tweets = tweepy.Paginator(
                    self.client.search_recent_tweets,
                    query=query,
                    tweet_fields=['created_at', 'author_id', 'public_metrics', 'context_annotations'],
                    user_fields=['username', 'name', 'public_metrics', 'verified'],
                    expansions=['author_id'],
                    max_results=min(20, max_results // len(search_queries))
                ).flatten(limit=max_results // len(search_queries))
                
                for tweet in tweets:
                    if tweet:
                        tweet_data = self.process_tweet(tweet)
                        if tweet_data:
                            results.append(tweet_data)
                
                # Rate limiting
                time.sleep(1)
                
            except Exception as e:
                print(f"Error searching Twitter: {e}")
                continue
        
        return results
    
    def process_tweet(self, tweet) -> Optional[Dict]:
        """Process a single tweet and extract relevant information"""
        try:
            # Get user information
            user = tweet.author_id
            if hasattr(tweet, 'includes') and 'users' in tweet.includes:
                user = next((u for u in tweet.includes['users'] if u.id == tweet.author_id), None)
            
            if not user:
                return None
            
            # Check if content is Wizards-related
            content = tweet.text.lower()
            keywords_found = self.find_wizards_keywords(content)
            
            if not keywords_found:
                return None
            
            # Calculate relevance score
            relevance_score = self.calculate_relevance_score(content, keywords_found, tweet.public_metrics)
            
            tweet_data = {
                'post_id': tweet.id,
                'platform': 'twitter',
                'content': tweet.text,
                'post_url': f"https://twitter.com/{user.username}/status/{tweet.id}",
                'likes_count': tweet.public_metrics.get('like_count', 0),
                'comments_count': tweet.public_metrics.get('reply_count', 0),
                'shares_count': tweet.public_metrics.get('retweet_count', 0),
                'posted_at': tweet.created_at,
                'keywords_found': keywords_found,
                'relevance_score': relevance_score,
                'user_data': {
                    'username': user.username,
                    'platform': 'twitter',
                    'display_name': user.name,
                    'followers_count': user.public_metrics.get('followers_count', 0),
                    'following_count': user.public_metrics.get('following_count', 0),
                    'post_count': user.public_metrics.get('tweet_count', 0),
                    'profile_url': f"https://twitter.com/{user.username}",
                    'is_verified': user.verified or False,
                    'engagement_score': self.calculate_user_engagement_score(user.public_metrics),
                    'last_activity': tweet.created_at
                }
            }
            
            return tweet_data
            
        except Exception as e:
            print(f"Error processing tweet: {e}")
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
    
    def calculate_relevance_score(self, content: str, keywords_found: List[str], metrics: Dict) -> float:
        """Calculate relevance score for a tweet"""
        score = 0.0
        
        # Base score from keywords
        score += len(keywords_found) * 0.3
        
        # Engagement boost
        total_engagement = metrics.get('like_count', 0) + metrics.get('retweet_count', 0) + metrics.get('reply_count', 0)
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
        
        return min(score, 5.0)  # Cap at 5.0
    
    def calculate_user_engagement_score(self, metrics: Dict) -> float:
        """Calculate engagement score for a user"""
        followers = metrics.get('followers_count', 0)
        following = metrics.get('following_count', 0)
        
        if followers == 0:
            return 0.0
        
        # Calculate engagement rate (simplified)
        engagement_rate = following / followers if followers > 0 else 0
        
        # Score based on follower count and engagement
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
    
    def get_user_tweets(self, username: str, count: int = 20) -> List[Dict]:
        """Get recent tweets from a specific user"""
        if not self.api:
            return []
        
        try:
            tweets = self.api.user_timeline(screen_name=username, count=count, tweet_mode='extended')
            results = []
            
            for tweet in tweets:
                content = tweet.full_text.lower()
                keywords_found = self.find_wizards_keywords(content)
                
                if keywords_found:
                    tweet_data = {
                        'post_id': tweet.id_str,
                        'platform': 'twitter',
                        'content': tweet.full_text,
                        'post_url': f"https://twitter.com/{username}/status/{tweet.id_str}",
                        'likes_count': tweet.favorite_count,
                        'comments_count': tweet.retweet_count,
                        'shares_count': tweet.retweet_count,
                        'posted_at': tweet.created_at,
                        'keywords_found': keywords_found,
                        'relevance_score': self.calculate_relevance_score(content, keywords_found, {
                            'like_count': tweet.favorite_count,
                            'retweet_count': tweet.retweet_count,
                            'reply_count': 0
                        })
                    }
                    results.append(tweet_data)
            
            return results
            
        except Exception as e:
            print(f"Error getting user tweets for {username}: {e}")
            return []
