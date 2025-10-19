#!/usr/bin/env python3
"""
Test script to verify Wiz Connect installation
"""

import sys
import importlib

def test_imports():
    """Test if all required modules can be imported"""
    required_modules = [
        'flask',
        'requests',
        'beautifulsoup4',
        'selenium',
        'pandas',
        'python-dotenv',
        'schedule',
        'tweepy',
        'instaloader',
        'selenium-wire',
        'webdriver-manager'
    ]
    
    print("Testing module imports...")
    failed_imports = []
    
    for module in required_modules:
        try:
            # Handle module names with hyphens
            import_name = module.replace('-', '_')
            importlib.import_module(import_name)
            print(f"✓ {module}")
        except ImportError as e:
            print(f"✗ {module} - {e}")
            failed_imports.append(module)
    
    return failed_imports

def test_database():
    """Test database functionality"""
    print("\nTesting database...")
    try:
        from database import Database
        db = Database("test.db")
        print("✓ Database module imported successfully")
        print("✓ Database initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        return False

def test_scrapers():
    """Test scraper modules"""
    print("\nTesting scraper modules...")
    try:
        from scrapers.twitter_scraper import TwitterScraper
        print("✓ Twitter scraper imported successfully")
    except Exception as e:
        print(f"✗ Twitter scraper failed: {e}")
    
    try:
        from scrapers.instagram_scraper import InstagramScraper
        print("✓ Instagram scraper imported successfully")
    except Exception as e:
        print(f"✗ Instagram scraper failed: {e}")
    
    try:
        from scrapers.tiktok_scraper import TikTokScraper
        print("✓ TikTok scraper imported successfully")
    except Exception as e:
        print(f"✗ TikTok scraper failed: {e}")

def test_content_analyzer():
    """Test content analyzer"""
    print("\nTesting content analyzer...")
    try:
        from content_analyzer import ContentAnalyzer
        analyzer = ContentAnalyzer()
        
        # Test with sample content
        test_content = "I love the Washington Wizards! Kyle Kuzma is amazing!"
        result = analyzer.analyze_content(test_content)
        
        print("✓ Content analyzer imported successfully")
        print(f"✓ Test analysis result: {len(result.get('keywords_found', []))} keywords found")
        return True
    except Exception as e:
        print(f"✗ Content analyzer test failed: {e}")
        return False

def test_config():
    """Test configuration"""
    print("\nTesting configuration...")
    try:
        from config import Config
        print("✓ Configuration module imported successfully")
        print(f"✓ Found {len(Config.WIZARDS_KEYWORDS)} Wizards keywords")
        print(f"✓ Found {len(Config.PLAYERS)} players configured")
        return True
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False

def main():
    """Main test function"""
    print("Wiz Connect Installation Test")
    print("=" * 40)
    
    # Test imports
    failed_imports = test_imports()
    
    # Test database
    db_success = test_database()
    
    # Test scrapers
    test_scrapers()
    
    # Test content analyzer
    analyzer_success = test_content_analyzer()
    
    # Test configuration
    config_success = test_config()
    
    # Summary
    print("\n" + "=" * 40)
    print("Test Summary:")
    print("=" * 40)
    
    if failed_imports:
        print(f"✗ {len(failed_imports)} modules failed to import:")
        for module in failed_imports:
            print(f"  - {module}")
        print("\nTo fix import issues, run:")
        print("pip install -r requirements.txt")
    else:
        print("✓ All required modules imported successfully")
    
    if db_success:
        print("✓ Database functionality working")
    else:
        print("✗ Database issues detected")
    
    if analyzer_success:
        print("✓ Content analyzer working")
    else:
        print("✗ Content analyzer issues detected")
    
    if config_success:
        print("✓ Configuration loaded successfully")
    else:
        print("✗ Configuration issues detected")
    
    # Overall status
    if not failed_imports and db_success and analyzer_success and config_success:
        print("\n🎉 Installation test PASSED!")
        print("You can now run the application with: python run.py")
    else:
        print("\n❌ Installation test FAILED!")
        print("Please fix the issues above before running the application.")

if __name__ == "__main__":
    main()
