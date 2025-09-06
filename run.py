#!/usr/bin/env python3
"""
Job Application Tracker - Main Entry Point

This script provides a command-line interface for the job application tracker.
It can be used to sync data, export applications, and manage the system.
"""

import argparse
import sys
import logging
from datetime import datetime

from application_tracker import ApplicationTracker
from github_scraper import GitHubInternshipScraper
from google_sheets_manager import GoogleSheetsManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def sync_internships():
    """Sync internships from GitHub repository"""
    print("🔄 Syncing internships from GitHub repository...")
    
    tracker = ApplicationTracker()
    if not tracker.initialize():
        print("❌ Failed to initialize application tracker")
        return False
    
    new_count = tracker.sync_internships_from_github()
    
    if new_count > 0:
        print(f"✅ Successfully synced {new_count} new internship opportunities")
    else:
        print("ℹ️ No new internship opportunities found")
    
    return True

def export_applications(filename=None):
    """Export applications to CSV"""
    print("📊 Exporting applications to CSV...")
    
    tracker = ApplicationTracker()
    if not tracker.initialize():
        print("❌ Failed to initialize application tracker")
        return False
    
    if not filename:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"job_applications_{timestamp}.csv"
    
    csv_file = tracker.export_to_csv(filename)
    
    if csv_file:
        print(f"✅ Applications exported to {csv_file}")
        return True
    else:
        print("❌ Failed to export applications")
        return False

def show_statistics():
    """Show application statistics"""
    print("📈 Application Statistics")
    print("=" * 50)
    
    tracker = ApplicationTracker()
    if not tracker.initialize():
        print("❌ Failed to initialize application tracker")
        return False
    
    stats = tracker.get_statistics()
    
    print(f"Total Applications: {stats['total_applications']}")
    print(f"Applied: {stats['applied_count']}")
    print(f"Interviews: {stats['interview_count']}")
    print(f"Accepted: {stats['accepted_count']}")
    
    print("\nStatus Breakdown:")
    for status, count in stats['by_status'].items():
        if count > 0:
            print(f"  {status}: {count}")
    
    print("\nTop Companies:")
    for company, count in list(stats['by_company'].items())[:10]:
        print(f"  {company}: {count}")
    
    return True

def setup_google_sheets():
    """Set up Google Sheets integration"""
    print("⚙️ Setting up Google Sheets integration...")
    
    manager = GoogleSheetsManager()
    
    if manager.authenticate():
        print("✅ Google Sheets authentication successful!")
        
        # Create spreadsheet if none exists
        from config import SPREADSHEET_ID
        if not SPREADSHEET_ID:
            spreadsheet_id = manager.create_spreadsheet()
            if spreadsheet_id:
                print(f"✅ Created new spreadsheet: {spreadsheet_id}")
                print(f"📊 Spreadsheet URL: {manager.get_spreadsheet_url()}")
                print(f"🔧 Add this to your .env file: SPREADSHEET_ID={spreadsheet_id}")
            else:
                print("❌ Failed to create spreadsheet")
                return False
        else:
            print(f"✅ Using existing spreadsheet: {SPREADSHEET_ID}")
            print(f"📊 Spreadsheet URL: {manager.get_spreadsheet_url()}")
        
        return True
    else:
        print("❌ Google Sheets authentication failed")
        print("💡 Make sure you have:")
        print("   1. Downloaded credentials.json from Google Cloud Console")
        print("   2. Enabled Google Sheets API")
        print("   3. Placed credentials.json in the project directory")
        return False

def test_scraper():
    """Test the GitHub scraper"""
    print("🧪 Testing GitHub scraper...")
    
    scraper = GitHubInternshipScraper()
    internships = scraper.get_all_internships()
    
    if internships:
        print(f"✅ Successfully scraped {len(internships)} internship opportunities")
        
        # Show first few examples
        print("\nSample opportunities:")
        for i, internship in enumerate(internships[:5]):
            print(f"  {i+1}. {internship['company']} - {internship['role']}")
        
        if len(internships) > 5:
            print(f"  ... and {len(internships) - 5} more")
        
        return True
    else:
        print("❌ Failed to scrape internships")
        return False

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Job Application Tracker - Command Line Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py sync                    # Sync internships from GitHub
  python run.py export                  # Export applications to CSV
  python run.py stats                   # Show application statistics
  python run.py setup                   # Set up Google Sheets
  python run.py test                    # Test GitHub scraper
  python run.py web                     # Launch web interface
        """
    )
    
    parser.add_argument(
        'command',
        choices=['sync', 'export', 'stats', 'setup', 'test', 'web'],
        help='Command to execute'
    )
    
    parser.add_argument(
        '--filename', '-f',
        help='Output filename for export command'
    )
    
    args = parser.parse_args()
    
    print("📋 Job Application Tracker")
    print("=" * 50)
    
    success = False
    
    if args.command == 'sync':
        success = sync_internships()
    elif args.command == 'export':
        success = export_applications(args.filename)
    elif args.command == 'stats':
        success = show_statistics()
    elif args.command == 'setup':
        success = setup_google_sheets()
    elif args.command == 'test':
        success = test_scraper()
    elif args.command == 'web':
        print("🚀 Launching web interface...")
        print("📱 Open your browser to http://localhost:8501")
        import subprocess
        subprocess.run([sys.executable, '-m', 'streamlit', 'run', 'app.py'])
        success = True
    
    if success:
        print("\n✅ Command completed successfully!")
    else:
        print("\n❌ Command failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
