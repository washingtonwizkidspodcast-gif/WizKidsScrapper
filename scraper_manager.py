import time
import threading
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from database import Database
from content_analyzer import ContentAnalyzer
from scrapers.twitter_scraper import TwitterScraper
from scrapers.instagram_scraper import InstagramScraper
from scrapers.tiktok_scraper import TikTokScraper

class ScraperManager:
    def __init__(self):
        self.db = Database()
        self.analyzer = ContentAnalyzer()
        self.scrapers = {
            'twitter': TwitterScraper(),
            'instagram': InstagramScraper(),
            'tiktok': TikTokScraper()
        }
        self.is_running = False
        self.search_thread = None
    
    def search_all_platforms(self, max_results_per_platform: int = 50) -> Dict[str, List[Dict]]:
        """Search all platforms for Washington Wizards content"""
        results = {}
        
        print(f"Starting search across all platforms at {datetime.now()}")
        
        # Search Twitter
        try:
            print("Searching Twitter...")
            twitter_results = self.scrapers['twitter'].search_wizards_content(max_results_per_platform)
            results['twitter'] = twitter_results
            print(f"Found {len(twitter_results)} Twitter results")
            
            # Store results in database
            self.store_results('twitter', twitter_results)
            
        except Exception as e:
            print(f"Error searching Twitter: {e}")
            results['twitter'] = []
        
        # Search Instagram
        try:
            print("Searching Instagram...")
            instagram_results = self.scrapers['instagram'].search_wizards_content(max_results_per_platform)
            results['instagram'] = instagram_results
            print(f"Found {len(instagram_results)} Instagram results")
            
            # Store results in database
            self.store_results('instagram', instagram_results)
            
        except Exception as e:
            print(f"Error searching Instagram: {e}")
            results['instagram'] = []
        
        # Search TikTok
        try:
            print("Searching TikTok...")
            tiktok_results = self.scrapers['tiktok'].search_wizards_content(max_results_per_platform)
            results['tiktok'] = tiktok_results
            print(f"Found {len(tiktok_results)} TikTok results")
            
            # Store results in database
            self.store_results('tiktok', tiktok_results)
            
        except Exception as e:
            print(f"Error searching TikTok: {e}")
            results['tiktok'] = []
        
        print(f"Search completed. Total results: {sum(len(platform_results) for platform_results in results.values())}")
        return results
    
    def store_results(self, platform: str, results: List[Dict]):
        """Store search results in database"""
        for result in results:
            try:
                # Store user data
                user_data = result.get('user_data')
                if user_data:
                    user_id = self.db.add_user(user_data)
                    
                    # Store post data
                    post_data = {
                        'user_id': user_id,
                        'post_id': result.get('post_id'),
                        'platform': platform,
                        'content': result.get('content'),
                        'post_url': result.get('post_url'),
                        'likes_count': result.get('likes_count', 0),
                        'comments_count': result.get('comments_count', 0),
                        'shares_count': result.get('shares_count', 0),
                        'posted_at': result.get('posted_at'),
                        'keywords_found': result.get('keywords_found', []),
                        'relevance_score': result.get('relevance_score', 0.0)
                    }
                    
                    self.db.add_post(post_data)
                
                # Log search
                self.db.log_search(platform, 'wizards_search', len(results))
                
            except Exception as e:
                print(f"Error storing result: {e}")
                continue
    
    def get_top_fans(self, platform: Optional[str] = None, limit: int = 50) -> List[Dict]:
        """Get top Washington Wizards fans"""
        if platform:
            users = self.db.get_users_by_platform(platform, limit)
        else:
            users = self.db.get_top_fans(limit)
        
        # Enhance user data with insights
        enhanced_users = []
        for user in users:
            # Get user's posts
            posts = self.db.get_user_posts(user['id'])
            
            # Analyze user
            insights = self.analyzer.extract_user_insights(user, posts)
            
            # Combine user data with insights
            enhanced_user = {**user, **insights}
            enhanced_users.append(enhanced_user)
        
        # Sort by relevance and engagement
        enhanced_users.sort(key=lambda x: (x.get('avg_relevance_score', 0), x.get('engagement_score', 0)), reverse=True)
        
        return enhanced_users
    
    def start_automated_search(self, interval_hours: int = 6):
        """Start automated search at regular intervals"""
        if self.is_running:
            print("Automated search is already running")
            return
        
        self.is_running = True
        self.search_thread = threading.Thread(target=self._automated_search_loop, args=(interval_hours,))
        self.search_thread.daemon = True
        self.search_thread.start()
        
        print(f"Started automated search every {interval_hours} hours")
    
    def stop_automated_search(self):
        """Stop automated search"""
        self.is_running = False
        if self.search_thread:
            self.search_thread.join()
        print("Stopped automated search")
    
    def _automated_search_loop(self, interval_hours: int):
        """Automated search loop"""
        while self.is_running:
            try:
                print(f"Running automated search at {datetime.now()}")
                self.search_all_platforms(max_results_per_platform=30)
                
                # Wait for next search
                time.sleep(interval_hours * 3600)
                
            except Exception as e:
                print(f"Error in automated search: {e}")
                time.sleep(3600)  # Wait 1 hour before retrying
    
    def export_fans_to_csv(self, filename: str = "wizards_fans.csv"):
        """Export fans data to CSV"""
        import pandas as pd
        
        fans = self.get_top_fans(limit=1000)
        
        # Prepare data for CSV
        csv_data = []
        for fan in fans:
            csv_data.append({
                'username': fan.get('username'),
                'platform': fan.get('platform'),
                'display_name': fan.get('display_name'),
                'followers_count': fan.get('followers_count'),
                'engagement_score': fan.get('engagement_score'),
                'avg_relevance_score': fan.get('avg_relevance_score', 0),
                'fan_percentage': fan.get('fan_percentage', 0),
                'is_high_value_fan': fan.get('is_high_value_fan', False),
                'engagement_level': fan.get('engagement_level', 'low'),
                'primary_content_type': fan.get('primary_content_type', 'general'),
                'profile_url': fan.get('profile_url'),
                'last_activity': fan.get('last_activity')
            })
        
        # Create DataFrame and save to CSV
        df = pd.DataFrame(csv_data)
        df.to_csv(filename, index=False)
        
        print(f"Exported {len(csv_data)} fans to {filename}")
        return filename
    
    def get_search_statistics(self) -> Dict:
        """Get search statistics"""
        stats = self.db.get_search_stats()
        
        # Add additional statistics
        total_users = sum(stats['platform_stats'].values())
        stats['total_users'] = total_users
        
        # Get recent activity
        recent_fans = self.get_top_fans(limit=10)
        stats['recent_top_fans'] = recent_fans
        
        return stats
    
    def search_specific_user(self, username: str, platform: str) -> Dict:
        """Search for posts from a specific user"""
        if platform not in self.scrapers:
            return {'error': f'Platform {platform} not supported'}
        
        try:
            scraper = self.scrapers[platform]
            
            if hasattr(scraper, 'get_user_posts'):
                posts = scraper.get_user_posts(username, count=20)
                
                # Analyze posts
                analyzed_posts = []
                for post in posts:
                    analysis = self.analyzer.analyze_content(post.get('content', ''))
                    analyzed_post = {**post, **analysis}
                    analyzed_posts.append(analyzed_post)
                
                return {
                    'username': username,
                    'platform': platform,
                    'posts': analyzed_posts,
                    'total_posts': len(analyzed_posts),
                    'wizards_related_posts': len([p for p in analyzed_posts if p.get('keywords_found')])
                }
            
        except Exception as e:
            return {'error': f'Error searching user {username}: {e}'}
    
    def cleanup(self):
        """Cleanup resources"""
        self.stop_automated_search()
        
        # Close TikTok scraper
        if hasattr(self.scrapers['tiktok'], 'close'):
            self.scrapers['tiktok'].close()
        
        print("Scraper manager cleaned up")
