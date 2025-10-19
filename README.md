# Wiz Connect - Washington Wizards Fan Finder

A comprehensive social media scraper designed to find and analyze Washington Wizards fans across Twitter/X, Instagram, and TikTok platforms. This tool helps podcast creators and content marketers identify potential subscribers and engage with the Washington Wizards community.

## Features

### 🔍 Multi-Platform Search
- **Twitter/X Integration**: Search for Wizards-related tweets, mentions, and fan discussions
- **Instagram Scraping**: Find posts, stories, and fan content on Instagram
- **TikTok Analysis**: Discover Wizards-related videos and trending content

### 🎯 Smart Content Analysis
- **Keyword Filtering**: Automatically identifies Washington Wizards related content
- **Player Recognition**: Detects mentions of current players (Kuzma, Poole, Deni, etc.)
- **Fan Identification**: Uses AI to determine if users are likely Wizards fans
- **Engagement Scoring**: Ranks users based on their engagement levels

### 📊 Analytics Dashboard
- **Real-time Statistics**: Track total fans found across platforms
- **Engagement Metrics**: Monitor likes, comments, shares, and follower counts
- **Fan Quality Scoring**: Identify high-value fans for targeted outreach
- **Content Type Analysis**: Categorize posts (highlights, news, fan content, etc.)

### 🤖 Automation
- **Scheduled Searches**: Automatically search for new fans at regular intervals
- **Background Processing**: Runs searches without manual intervention
- **Data Export**: Export fan lists to CSV for external use

### 💾 Data Management
- **SQLite Database**: Store and manage fan data locally
- **Search History**: Track all search activities and results
- **User Profiles**: Detailed analysis of individual fans and their content

## Installation

### Prerequisites
- Python 3.8 or higher
- Chrome browser (for TikTok scraping)
- Social media API keys (optional but recommended)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "Wiz Connect"
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp config.py.example .env
   # Edit .env with your API keys and credentials
   ```

4. **Initialize the database**
   ```bash
   python -c "from database import Database; Database().init_database()"
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the web interface**
   Open your browser and go to `http://localhost:5000`

## Configuration

### API Keys Setup

#### Twitter/X API
1. Go to [Twitter Developer Portal](https://developer.twitter.com)
2. Create a new app
3. Generate API keys and bearer token
4. Add them to your `.env` file:
   ```
   TWITTER_API_KEY=your_api_key
   TWITTER_API_SECRET=your_api_secret
   TWITTER_BEARER_TOKEN=your_bearer_token
   ```

#### Instagram
- Instagram has strict API limitations
- The app uses web scraping methods
- Add your Instagram credentials to `.env`:
   ```
   INSTAGRAM_USERNAME=your_username
   INSTAGRAM_PASSWORD=your_password
   ```

#### TikTok
- TikTok doesn't provide public APIs
- The app uses web scraping with Selenium
- Add your TikTok username to `.env`:
   ```
   TIKTOK_USERNAME=your_username
   ```

## Usage

### Web Interface

1. **Dashboard**: View overview statistics and recent activity
2. **Search**: Manually search for fans across all platforms
3. **Fans**: Browse and filter discovered fans
4. **Stats**: View detailed analytics and engagement metrics
5. **Automation**: Set up automated searches
6. **Settings**: Configure API keys and search filters

### Manual Search

1. Go to the Search page
2. Select platforms to search
3. Choose number of results per platform
4. Click "Start Search"
5. View results in real-time

### Automation

1. Go to the Automation page
2. Set search interval (1-24 hours)
3. Configure platforms to monitor
4. Start automation
5. Monitor progress in the dashboard

### Export Data

1. Go to the Fans page
2. Click "Export CSV" button
3. Download the CSV file with all fan data
4. Use the data for external marketing tools

## Key Features for Podcast Growth

### Fan Identification
- **High-Value Fans**: Users with high engagement and Wizards-related content
- **Content Creators**: Users who regularly post about the team
- **Active Community Members**: Users with consistent Wizards discussions

### Engagement Opportunities
- **Recent Activity**: Find fans who are currently active
- **Content Types**: Identify fans who post highlights, news, or opinions
- **Sentiment Analysis**: Find positive fans who might be interested in your podcast

### Outreach Strategy
- **Direct Engagement**: Like, comment, and share fan posts
- **Follow Strategy**: Follow fans to build relationships
- **Content Collaboration**: Identify fans who might be interested in podcast content

## Database Schema

### Users Table
- User profile information
- Platform details
- Follower/following counts
- Engagement scores
- Verification status

### Posts Table
- Post content and metadata
- Engagement metrics
- Keywords found
- Relevance scores
- Platform information

### Search History Table
- Search operations log
- Results count
- Platform information
- Timestamps

## API Endpoints

### Search
- `POST /api/search` - Start manual search
- `GET /api/fans` - Get fans list
- `GET /api/stats` - Get statistics

### Automation
- `POST /api/automation/start` - Start automation
- `POST /api/automation/stop` - Stop automation

### Data Export
- `GET /export` - Export fans to CSV

## Troubleshooting

### Common Issues

1. **Rate Limiting**
   - Reduce search frequency
   - Use longer intervals for automation
   - Monitor API usage

2. **Instagram Login Issues**
   - Check credentials
   - Enable 2FA if needed
   - Use a dedicated account

3. **TikTok Scraping Issues**
   - Update Chrome browser
   - Check internet connection
   - Verify TikTok accessibility

4. **Database Errors**
   - Check file permissions
   - Verify SQLite installation
   - Reset database if needed

### Performance Optimization

1. **Search Limits**
   - Use reasonable result limits (25-100 per platform)
   - Avoid searching too frequently
   - Monitor system resources

2. **Database Maintenance**
   - Regularly clean old data
   - Optimize database queries
   - Monitor database size

## Legal Considerations

- **Terms of Service**: Ensure compliance with each platform's ToS
- **Rate Limits**: Respect API rate limits and usage policies
- **Data Privacy**: Handle user data responsibly
- **Fair Use**: Use scraped data ethically and legally

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational and personal use. Please ensure you comply with all applicable terms of service and legal requirements when using this tool.

## Support

For issues, questions, or feature requests, please open an issue in the repository or contact the development team.

---

**Note**: This tool is designed to help podcast creators find and engage with Washington Wizards fans. Always use the tool responsibly and in compliance with platform terms of service and applicable laws.
