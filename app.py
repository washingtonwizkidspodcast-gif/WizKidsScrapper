from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
import os
import pandas as pd
from datetime import datetime, timedelta
from scraper_manager import ScraperManager
from database import Database

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# Initialize components
scraper_manager = ScraperManager()
db = Database()

@app.route('/')
def index():
    """Main dashboard"""
    stats = scraper_manager.get_search_statistics()
    recent_fans = scraper_manager.get_top_fans(limit=10)
    
    return render_template('index.html', stats=stats, recent_fans=recent_fans)

@app.route('/search')
def search():
    """Search page"""
    return render_template('search.html')

@app.route('/api/search', methods=['POST'])
def api_search():
    """API endpoint for searching social media"""
    try:
        data = request.get_json()
        max_results = data.get('max_results', 50)
        
        # Start search
        results = scraper_manager.search_all_platforms(max_results_per_platform=max_results)
        
        return jsonify({
            'success': True,
            'results': results,
            'total_results': sum(len(platform_results) for platform_results in results.values())
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/fans')
def fans():
    """Fans listing page"""
    platform = request.args.get('platform')
    limit = int(request.args.get('limit', 50))
    
    fans = scraper_manager.get_top_fans(platform=platform, limit=limit)
    
    return render_template('fans.html', fans=fans, platform=platform)

@app.route('/api/fans')
def api_fans():
    """API endpoint for getting fans data"""
    platform = request.args.get('platform')
    limit = int(request.args.get('limit', 50))
    
    fans = scraper_manager.get_top_fans(platform=platform, limit=limit)
    
    return jsonify(fans)

@app.route('/user/<username>')
def user_profile(username):
    """User profile page"""
    platform = request.args.get('platform', 'twitter')
    
    user_data = scraper_manager.search_specific_user(username, platform)
    
    return render_template('user_profile.html', user_data=user_data, username=username, platform=platform)

@app.route('/export')
def export_fans():
    """Export fans to CSV"""
    try:
        filename = scraper_manager.export_fans_to_csv()
        return send_file(filename, as_attachment=True, download_name='wizards_fans.csv')
    except Exception as e:
        flash(f'Error exporting data: {e}', 'error')
        return redirect(url_for('fans'))

@app.route('/automation')
def automation():
    """Automation settings page"""
    return render_template('automation.html')

@app.route('/api/automation/start', methods=['POST'])
def start_automation():
    """Start automated searching"""
    try:
        data = request.get_json()
        interval_hours = data.get('interval_hours', 6)
        
        scraper_manager.start_automated_search(interval_hours)
        
        return jsonify({
            'success': True,
            'message': f'Automated search started with {interval_hours} hour intervals'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/automation/stop', methods=['POST'])
def stop_automation():
    """Stop automated searching"""
    try:
        scraper_manager.stop_automated_search()
        
        return jsonify({
            'success': True,
            'message': 'Automated search stopped'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/stats')
def stats():
    """Statistics page"""
    stats = scraper_manager.get_search_statistics()
    
    return render_template('stats.html', stats=stats)

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics"""
    stats = scraper_manager.get_search_statistics()
    return jsonify(stats)

@app.route('/settings')
def settings():
    """Settings page"""
    return render_template('settings.html')

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
