# 📋 Job Application Tracker

A comprehensive job application tracking system that automatically scrapes internship opportunities from the [Summer 2026 Internships repository](https://github.com/SimplifyJobs/Summer2026-Internships) and logs your applications to Google Sheets.

## ✨ Features

- **🔄 Automatic Sync**: Fetch latest internship opportunities from GitHub
- **📊 Google Sheets Integration**: Log all applications in a shared spreadsheet
- **📈 Progress Tracking**: Monitor application status and statistics
- **🔍 Search & Filter**: Find applications by company, role, or location
- **📱 Web Interface**: User-friendly Streamlit dashboard
- **📤 Export**: Export data to CSV for backup
- **🎯 Status Management**: Track application progress from "Not Applied" to "Accepted"

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Sheets API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Sheets API
4. Create credentials (OAuth 2.0 Client ID)
5. Download the `credentials.json` file
6. Place it in your project directory

### 3. Configure Environment

1. Copy `env_example.txt` to `.env`
2. Update the configuration as needed:

```bash
cp env_example.txt .env
```

### 4. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### Initial Setup

1. **First Run**: The app will guide you through Google Sheets authentication
2. **Create Spreadsheet**: If no spreadsheet ID is configured, a new one will be created automatically
3. **Sync Data**: Click "Sync from GitHub" to fetch internship opportunities

### Managing Applications

#### Viewing Applications
- **All Applications**: Browse all available opportunities
- **Search & Filter**: Find specific companies or roles
- **Statistics**: Track your application progress

#### Updating Status
- **Mark as Applied**: Quickly mark applications as applied
- **Update Status**: Change to any status (Under Review, Interview Scheduled, etc.)
- **Add Notes**: Track additional information

#### Application Statuses
- `Not Applied` - Default status for new opportunities
- `Applied` - Application submitted
- `Under Review` - Application being reviewed
- `Interview Scheduled` - Interview scheduled
- `Interview Completed` - Interview completed
- `Rejected` - Application rejected
- `Accepted` - Application accepted
- `Withdrawn` - Application withdrawn

### Bulk Operations

- **Sync from GitHub**: Fetch latest opportunities
- **Export to CSV**: Backup your data
- **Refresh Data**: Reload from Google Sheets

## 🏗️ Project Structure

```
Scrape-Intern/
├── app.py                      # Main Streamlit application
├── application_tracker.py      # Core application logic
├── github_scraper.py          # GitHub repository scraper
├── google_sheets_manager.py   # Google Sheets integration
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── env_example.txt           # Environment variables template
└── README.md                 # This file
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Google Sheets Configuration
GOOGLE_SHEETS_CREDENTIALS_FILE=credentials.json
GOOGLE_SHEETS_TOKEN_FILE=token.json
SPREADSHEET_ID=your_spreadsheet_id_here
SHEET_NAME=Job Applications
```

### Google Sheets Setup

1. **Credentials File**: Download from Google Cloud Console
2. **Token File**: Generated automatically on first run
3. **Spreadsheet ID**: Found in the URL of your Google Sheet
4. **Sheet Name**: Name of the worksheet (default: "Job Applications")

## 📊 Data Schema

The application tracks the following information for each opportunity:

| Field | Description |
|-------|-------------|
| Company | Company name |
| Role | Job title/role |
| Location | Job location |
| Application URL | Direct application link |
| Simplify URL | Simplify job page |
| Status | Application status |
| Date Applied | When you applied |
| Notes | Additional notes |
| Last Updated | Last modification time |

## 🛠️ Development

### Running Tests

```bash
# Test GitHub scraper
python github_scraper.py

# Test Google Sheets integration
python google_sheets_manager.py

# Test application tracker
python application_tracker.py
```

### Adding New Features

1. **New Scrapers**: Add to `github_scraper.py`
2. **New Integrations**: Extend `google_sheets_manager.py`
3. **New UI Components**: Modify `app.py`
4. **New Status Types**: Update `APPLICATION_STATUSES` in `config.py`

## 🔒 Security Notes

- **Credentials**: Never commit `credentials.json` or `token.json` to version control
- **Environment Variables**: Use `.env` file for sensitive configuration
- **Google Sheets**: Ensure proper permissions for your spreadsheet

## 🐛 Troubleshooting

### Common Issues

1. **Authentication Error**
   - Ensure `credentials.json` is in the project directory
   - Check Google Cloud Console project settings

2. **Permission Denied**
   - Verify Google Sheets API is enabled
   - Check spreadsheet sharing permissions

3. **No Data Found**
   - Click "Sync from GitHub" to fetch opportunities
   - Check internet connection

4. **Import Errors**
   - Run `pip install -r requirements.txt`
   - Check Python version compatibility

### Getting Help

- Check the application logs for detailed error messages
- Verify your Google Sheets configuration
- Ensure all dependencies are installed correctly

## 📈 Future Enhancements

- [ ] Email notifications for new opportunities
- [ ] Integration with job boards (LinkedIn, Indeed)
- [ ] Resume/CV tracking
- [ ] Interview scheduling integration
- [ ] Analytics dashboard
- [ ] Mobile app support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- [SimplifyJobs](https://github.com/SimplifyJobs) for maintaining the internship repository
- [Pitt Computer Science Club](https://github.com/pittcsc) for the original internship list
- Google Sheets API for data storage
- Streamlit for the web interface

---

**Happy job hunting! 🎯**
