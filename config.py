import os
from dotenv import load_dotenv

load_dotenv()

# GitHub Configuration
GITHUB_REPO_URL = "https://github.com/SimplifyJobs/Summer2026-Internships"
GITHUB_RAW_URL = "https://raw.githubusercontent.com/SimplifyJobs/Summer2026-Internships/dev/README.md"

# Google Sheets Configuration
GOOGLE_SHEETS_CREDENTIALS_FILE = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE', 'credentials.json')
GOOGLE_SHEETS_TOKEN_FILE = os.getenv('GOOGLE_SHEETS_TOKEN_FILE', 'token.json')
SPREADSHEET_ID = os.getenv('SPREADSHEET_ID')  # You'll need to set this in .env file

# Application Status Options
APPLICATION_STATUSES = [
    'Not Applied',
    'Applied',
    'Under Review',
    'Interview Scheduled',
    'Interview Completed',
    'Rejected',
    'Accepted',
    'Withdrawn'
]

# Sheet Configuration
SHEET_NAME = 'Job Applications'
HEADERS = [
    'Company',
    'Role',
    'Location',
    'Application URL',
    'Simplify URL',
    'Status',
    'Date Applied',
    'Notes',
    'Last Updated'
]
