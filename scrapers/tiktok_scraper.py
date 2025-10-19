import requests
import time
import re
import json
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from config import Config

class TikTokScraper:
    def __init__(self):
        self.driver = None
        self.initialize_driver()
    
    def initialize_driver(self):
        """Initialize Chrome driver for TikTok scraping"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36")
            
            self.driver = webdriver.Chrome(
                service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
                options=chrome_options
            )
            
            print("TikTok scraper initialized successfully")
            
        except Exception as e:
            print(f"Error initializing TikTok scraper: {e}")
    
    def search_wizards_content(self, max_results: int = 100) -> List[Dict]:
        """Search for Washington Wizards related content on TikTok"""
        if not self.driver:
            print("TikTok driver not initialized")
            return []
        
        results = []
        
        # Search terms for TikTok
        search_terms = [
            'washington wizards', 'wizards', 'dc wizards', 'kyle kuzma',
            'jordan poole', 'deni avdija', 'wizards fan', 'wizards highlights'
        ]
        
        for search_term in search_terms:
            try:
                search_results = self.search_tiktok_hashtag(search_term, max_results // len(search_terms))
                results.extend(search_results)
                
                time.sleep(2)  # Rate limiting
                
            except Exception as e:
                print(f"Error searching TikTok for '{search_term}': {e}")
                continue
        
        return results
    
    def search_tiktok_hashtag(self, hashtag: str, max_results: int) -> List[Dict]:
        """Search for TikTok videos using a hashtag"""
        results = []
        
        try:
            # Navigate to TikTok search
            search_url = f"https://www.tiktok.com/search?q={hashtag.replace(' ', '%20')}"
            self.driver.get(search_url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            time.sleep(3)  # Additional wait for dynamic content
            
            # Scroll to load more content
            for _ in range(3):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Find video elements
            video_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-e2e='search-card-item']")
            
            count = 0
            for element in video_elements:
                if count >= max_results:
                    break
                
                try:
                    post_data = self.process_tiktok_element(element)
                    if post_data:
                        results.append(post_data)
                        count += 1
                        
                except Exception as e:
                    print(f"Error processing TikTok element: {e}")
                    continue
            
        except Exception as e:
            print(f"Error searching TikTok hashtag '{hashtag}': {e}")
        
        return results
    
    def process_tiktok_element(self, element) -> Optional[Dict]:
        """Process a single TikTok video element"""
        try:
            # Extract video information
            video_link = None
            try:
                link_element = element.find_element(By.CSS_SELECTOR, "a")
                video_link = link_element.get_attribute("href")
            except:
                pass
            
            # Extract username
            username = None
            try:
                username_element = element.find_element(By.CSS_SELECTOR, "[data-e2e='search-card-user-unique-id']")
                username = username_element.text
            except:
                pass
            
            # Extract video description/caption
            caption = ""
            try:
                caption_element = element.find_element(By.CSS_SELECTOR, "[data-e2e='search-card-desc']")
                caption = caption_element.text.lower()
            except:
                pass
            
            # Check if content is Wizards-related
            keywords_found = self.find_wizards_keywords(caption)
            
            if not keywords_found:
                return None
            
            # Extract engagement metrics
            likes = 0
            comments = 0
            shares = 0
            
            try:
                # These selectors might need adjustment based on TikTok's current structure
                likes_element = element.find_element(By.CSS_SELECTOR, "[data-e2e='search-card-like-count']")
                likes = self.parse_engagement_number(likes_element.text)
            except:
                pass
            
            try:
                comments_element = element.find_element(By.CSS_SELECTOR, "[data-e2e='search-card-comment-count']")
                comments = self.parse_engagement_number(comments_element.text)
            except:
                pass
            
            try:
                shares_element = element.find_element(By.CSS_SELECTOR, "[data-e2e='search-card-share-count']")
                shares = self.parse_engagement_number(shares_element.text)
            except:
                pass
            
            # Calculate relevance score
            relevance_score = self.calculate_relevance_score(caption, keywords_found, likes, comments, shares)
            
            post_data = {
                'post_id': video_link.split('/')[-1] if video_link else f"tiktok_{int(time.time())}",
                'platform': 'tiktok',
                'content': caption,
                'post_url': video_link or "",
                'likes_count': likes,
                'comments_count': comments,
                'shares_count': shares,
                'posted_at': datetime.now(),  # TikTok doesn't always show exact timestamps
                'keywords_found': keywords_found,
                'relevance_score': relevance_score,
                'user_data': {
                    'username': username or "unknown",
                    'platform': 'tiktok',
                    'display_name': username or "unknown",
                    'followers_count': 0,  # Not easily accessible without additional API calls
                    'following_count': 0,
                    'post_count': 0,
                    'profile_url': f"https://www.tiktok.com/@{username}" if username else "",
                    'is_verified': False,
                    'engagement_score': self.calculate_user_engagement_score(likes, comments, shares),
                    'last_activity': datetime.now(),
                    'bio': ""
                }
            }
            
            return post_data
            
        except Exception as e:
            print(f"Error processing TikTok element: {e}")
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
    
    def calculate_relevance_score(self, content: str, keywords_found: List[str], likes: int, comments: int, shares: int) -> float:
        """Calculate relevance score for a TikTok video"""
        score = 0.0
        
        # Base score from keywords
        score += len(keywords_found) * 0.3
        
        # Engagement boost
        total_engagement = likes + comments + shares
        if total_engagement > 0:
            score += min(total_engagement / 1000, 2.0)  # Cap at 2.0
        
        # Content quality indicators
        if any(word in content for word in ['game', 'highlight', 'score', 'win', 'loss']):
            score += 0.5
        
        if any(word in content for word in ['fan', 'love', 'support', 'team']):
            score += 0.3
        
        # Hashtag bonus
        hashtag_count = len(re.findall(r'#\w+', content))
        score += min(hashtag_count * 0.1, 0.5)
        
        return min(score, 5.0)  # Cap at 5.0
    
    def calculate_user_engagement_score(self, likes: int, comments: int, shares: int) -> float:
        """Calculate engagement score for a TikTok user"""
        total_engagement = likes + comments + shares
        
        if total_engagement == 0:
            return 0.0
        
        # Score based on engagement
        if total_engagement < 100:
            return 1.0
        elif total_engagement < 1000:
            return 2.0
        elif total_engagement < 10000:
            return 3.0
        elif total_engagement < 100000:
            return 4.0
        else:
            return 5.0
    
    def parse_engagement_number(self, text: str) -> int:
        """Parse engagement numbers like '1.2K' or '1.5M'"""
        if not text:
            return 0
        
        text = text.upper().replace(',', '')
        
        if 'K' in text:
            return int(float(text.replace('K', '')) * 1000)
        elif 'M' in text:
            return int(float(text.replace('M', '')) * 1000000)
        elif 'B' in text:
            return int(float(text.replace('B', '')) * 1000000000)
        else:
            try:
                return int(text)
            except:
                return 0
    
    def close(self):
        """Close the browser driver"""
        if self.driver:
            self.driver.quit()
