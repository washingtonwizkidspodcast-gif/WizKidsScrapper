import re
from typing import List, Dict, Tuple
from config import Config

class ContentAnalyzer:
    def __init__(self):
        self.wizards_keywords = Config.WIZARDS_KEYWORDS
        self.players = Config.PLAYERS
    
    def analyze_content(self, content: str) -> Dict:
        """Analyze content for Washington Wizards relevance"""
        content_lower = content.lower()
        
        # Find keywords
        keywords_found = self.find_keywords(content_lower)
        
        # Calculate relevance score
        relevance_score = self.calculate_relevance_score(content_lower, keywords_found)
        
        # Determine content type
        content_type = self.determine_content_type(content_lower, keywords_found)
        
        # Extract sentiment
        sentiment = self.analyze_sentiment(content_lower, keywords_found)
        
        # Find mentions
        mentions = self.find_mentions(content)
        
        # Find hashtags
        hashtags = self.find_hashtags(content)
        
        return {
            'keywords_found': keywords_found,
            'relevance_score': relevance_score,
            'content_type': content_type,
            'sentiment': sentiment,
            'mentions': mentions,
            'hashtags': hashtags,
            'is_wizards_fan': self.is_likely_wizards_fan(content_lower, keywords_found)
        }
    
    def find_keywords(self, content: str) -> List[str]:
        """Find Washington Wizards related keywords in content"""
        keywords_found = []
        
        # Check main keywords
        for keyword in self.wizards_keywords:
            if keyword.lower() in content:
                keywords_found.append(keyword)
        
        # Check player names
        for player, variations in self.players.items():
            for variation in variations:
                if variation.lower() in content:
                    keywords_found.append(player)
                    break
        
        return list(set(keywords_found))
    
    def calculate_relevance_score(self, content: str, keywords_found: List[str]) -> float:
        """Calculate relevance score for content"""
        score = 0.0
        
        # Base score from keywords
        score += len(keywords_found) * 0.3
        
        # Bonus for multiple keyword matches
        if len(keywords_found) > 1:
            score += 0.5
        
        # Content quality indicators
        quality_indicators = [
            'game', 'highlight', 'score', 'win', 'loss', 'playoff', 'season',
            'draft', 'trade', 'injury', 'stats', 'performance'
        ]
        
        for indicator in quality_indicators:
            if indicator in content:
                score += 0.2
        
        # Fan engagement indicators
        fan_indicators = [
            'fan', 'love', 'support', 'team', 'go wizards', 'wizards nation',
            'dc basketball', 'capital one arena', 'game day'
        ]
        
        for indicator in fan_indicators:
            if indicator in content:
                score += 0.3
        
        # Hashtag bonus
        hashtag_count = len(re.findall(r'#\w+', content))
        score += min(hashtag_count * 0.1, 0.5)
        
        # Exclamation and excitement
        excitement_count = content.count('!')
        score += min(excitement_count * 0.05, 0.3)
        
        return min(score, 5.0)  # Cap at 5.0
    
    def determine_content_type(self, content: str, keywords_found: List[str]) -> str:
        """Determine the type of content"""
        if any(word in content for word in ['highlight', 'play', 'shot', 'dunk']):
            return 'highlight'
        elif any(word in content for word in ['game', 'score', 'win', 'loss', 'result']):
            return 'game_related'
        elif any(word in content for word in ['trade', 'draft', 'signing', 'news']):
            return 'news'
        elif any(word in content for word in ['fan', 'love', 'support', 'team']):
            return 'fan_content'
        elif any(word in content for word in ['injury', 'status', 'update']):
            return 'injury_update'
        elif any(player in content for player in self.players.keys()):
            return 'player_focused'
        else:
            return 'general'
    
    def analyze_sentiment(self, content: str, keywords_found: List[str]) -> str:
        """Analyze sentiment of the content"""
        positive_words = [
            'love', 'amazing', 'great', 'awesome', 'fantastic', 'excellent',
            'best', 'win', 'victory', 'proud', 'excited', 'happy'
        ]
        
        negative_words = [
            'hate', 'terrible', 'awful', 'worst', 'disappointed', 'sad',
            'lose', 'loss', 'bad', 'angry', 'frustrated'
        ]
        
        positive_count = sum(1 for word in positive_words if word in content)
        negative_count = sum(1 for word in negative_words if word in content)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def find_mentions(self, content: str) -> List[str]:
        """Find user mentions in content"""
        mentions = re.findall(r'@(\w+)', content)
        return mentions
    
    def find_hashtags(self, content: str) -> List[str]:
        """Find hashtags in content"""
        hashtags = re.findall(r'#(\w+)', content)
        return hashtags
    
    def is_likely_wizards_fan(self, content: str, keywords_found: List[str]) -> bool:
        """Determine if the user is likely a Washington Wizards fan"""
        # Must have at least one Wizards keyword
        if not keywords_found:
            return False
        
        # Fan indicators
        fan_indicators = [
            'fan', 'love', 'support', 'team', 'go wizards', 'wizards nation',
            'dc basketball', 'my team', 'our team'
        ]
        
        fan_count = sum(1 for indicator in fan_indicators if indicator in content)
        
        # Player knowledge indicators
        player_indicators = [
            'kuzma', 'poole', 'deni', 'gafford', 'kispert', 'bilal'
        ]
        
        player_count = sum(1 for indicator in player_indicators if indicator in content)
        
        # Engagement indicators
        engagement_indicators = [
            '!', '🔥', '💯', 'go', 'let\'s go', 'we got this'
        ]
        
        engagement_count = sum(1 for indicator in engagement_indicators if indicator in content)
        
        # Scoring system
        score = 0
        score += len(keywords_found) * 2  # Keywords are most important
        score += fan_count * 3  # Fan language
        score += player_count * 2  # Player knowledge
        score += min(engagement_count, 3)  # Engagement (capped)
        
        return score >= 5  # Threshold for likely fan
    
    def extract_user_insights(self, user_data: Dict, posts: List[Dict]) -> Dict:
        """Extract insights about a user based on their posts"""
        if not posts:
            return {}
        
        # Analyze all posts
        all_analyses = [self.analyze_content(post.get('content', '')) for post in posts]
        
        # Calculate user-level metrics
        total_relevance = sum(analysis['relevance_score'] for analysis in all_analyses)
        avg_relevance = total_relevance / len(all_analyses) if all_analyses else 0
        
        # Count content types
        content_types = {}
        for analysis in all_analyses:
            content_type = analysis['content_type']
            content_types[content_type] = content_types.get(content_type, 0) + 1
        
        # Determine primary content type
        primary_content_type = max(content_types.items(), key=lambda x: x[1])[0] if content_types else 'general'
        
        # Sentiment analysis
        sentiments = [analysis['sentiment'] for analysis in all_analyses]
        sentiment_counts = {sentiment: sentiments.count(sentiment) for sentiment in set(sentiments)}
        primary_sentiment = max(sentiment_counts.items(), key=lambda x: x[1])[0] if sentiment_counts else 'neutral'
        
        # Fan likelihood
        fan_posts = sum(1 for analysis in all_analyses if analysis['is_wizards_fan'])
        fan_percentage = (fan_posts / len(all_analyses)) * 100 if all_analyses else 0
        
        # Engagement level
        total_engagement = sum(
            post.get('likes_count', 0) + post.get('comments_count', 0) + post.get('shares_count', 0)
            for post in posts
        )
        avg_engagement = total_engagement / len(posts) if posts else 0
        
        return {
            'avg_relevance_score': avg_relevance,
            'primary_content_type': primary_content_type,
            'content_type_distribution': content_types,
            'primary_sentiment': primary_sentiment,
            'sentiment_distribution': sentiment_counts,
            'fan_percentage': fan_percentage,
            'avg_engagement': avg_engagement,
            'total_posts_analyzed': len(posts),
            'is_high_value_fan': fan_percentage > 70 and avg_relevance > 3.0,
            'engagement_level': self.categorize_engagement_level(avg_engagement)
        }
    
    def categorize_engagement_level(self, avg_engagement: float) -> str:
        """Categorize user engagement level"""
        if avg_engagement >= 1000:
            return 'high'
        elif avg_engagement >= 100:
            return 'medium'
        else:
            return 'low'
