import logging
from typing import List, Dict, Optional
from datetime import datetime
import pandas as pd

from github_scraper import GitHubInternshipScraper
from google_sheets_manager import GoogleSheetsManager
from config import APPLICATION_STATUSES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ApplicationTracker:
    def __init__(self):
        self.github_scraper = GitHubInternshipScraper()
        self.sheets_manager = GoogleSheetsManager()
        self.applications = []
    
    def initialize(self) -> bool:
        """Initialize the application tracker"""
        logger.info("Initializing Application Tracker...")
        
        # Authenticate with Google Sheets
        if not self.sheets_manager.authenticate():
            logger.error("Failed to authenticate with Google Sheets")
            return False
        
        # Load existing applications
        self.applications = self.sheets_manager.get_all_applications()
        logger.info(f"Loaded {len(self.applications)} existing applications")
        
        return True
    
    def sync_internships_from_github(self) -> int:
        """Sync internship opportunities from GitHub repository"""
        logger.info("Syncing internships from GitHub repository...")
        
        # Get all internships from GitHub
        internships = self.github_scraper.get_all_internships()
        
        if not internships:
            logger.warning("No internships found from GitHub")
            return 0
        
        # Filter out internships that already exist
        existing_companies_roles = set()
        for app in self.applications:
            key = f"{app['company']}|{app['role']}"
            existing_companies_roles.add(key)
        
        new_internships = []
        for internship in internships:
            key = f"{internship['company']}|{internship['role']}"
            if key not in existing_companies_roles:
                new_internships.append(internship)
        
        if new_internships:
            # Add new internships to Google Sheets
            added_count = self.sheets_manager.add_multiple_internships(new_internships)
            
            # Refresh local applications list
            self.applications = self.sheets_manager.get_all_applications()
            
            logger.info(f"Added {added_count} new internship opportunities")
            return added_count
        else:
            logger.info("No new internship opportunities found")
            return 0
    
    def apply_to_job(self, row_index: int, notes: str = "") -> bool:
        """Mark a job as applied"""
        return self.update_application_status(row_index, "Applied", notes)
    
    def update_application_status(self, row_index: int, status: str, notes: str = "") -> bool:
        """Update application status"""
        if status not in APPLICATION_STATUSES:
            logger.error(f"Invalid status: {status}")
            return False
        
        success = self.sheets_manager.update_application_status(row_index, status, notes)
        
        if success:
            # Update local applications list
            self.applications = self.sheets_manager.get_all_applications()
            logger.info(f"Updated application status to '{status}' for row {row_index}")
        
        return success
    
    def get_applications_by_status(self, status: str) -> List[Dict]:
        """Get applications filtered by status"""
        return [app for app in self.applications if app['status'] == status]
    
    def get_applications_by_company(self, company: str) -> List[Dict]:
        """Get applications filtered by company"""
        return [app for app in self.applications if company.lower() in app['company'].lower()]
    
    def search_applications(self, query: str) -> List[Dict]:
        """Search applications by company, role, or location"""
        query_lower = query.lower()
        results = []
        
        for app in self.applications:
            if (query_lower in app['company'].lower() or 
                query_lower in app['role'].lower() or 
                query_lower in app['location'].lower()):
                results.append(app)
        
        return results
    
    def get_statistics(self) -> Dict:
        """Get application statistics"""
        if not self.applications:
            return {
                'total_applications': 0,
                'by_status': {},
                'by_company': {},
                'applied_count': 0,
                'interview_count': 0,
                'accepted_count': 0
            }
        
        # Count by status
        status_counts = {}
        for status in APPLICATION_STATUSES:
            status_counts[status] = len(self.get_applications_by_status(status))
        
        # Count by company
        company_counts = {}
        for app in self.applications:
            company = app['company']
            company_counts[company] = company_counts.get(company, 0) + 1
        
        # Sort companies by count
        company_counts = dict(sorted(company_counts.items(), key=lambda x: x[1], reverse=True))
        
        return {
            'total_applications': len(self.applications),
            'by_status': status_counts,
            'by_company': company_counts,
            'applied_count': status_counts.get('Applied', 0),
            'interview_count': status_counts.get('Interview Scheduled', 0) + status_counts.get('Interview Completed', 0),
            'accepted_count': status_counts.get('Accepted', 0)
        }
    
    def export_to_csv(self, filename: str = None) -> str:
        """Export applications to CSV"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"job_applications_{timestamp}.csv"
        
        if not self.applications:
            logger.warning("No applications to export")
            return ""
        
        df = pd.DataFrame(self.applications)
        df.to_csv(filename, index=False)
        logger.info(f"Exported {len(self.applications)} applications to {filename}")
        return filename
    
    def get_recent_applications(self, days: int = 7) -> List[Dict]:
        """Get applications from the last N days"""
        from datetime import timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_apps = []
        
        for app in self.applications:
            if app['date_applied']:
                try:
                    app_date = datetime.strptime(app['date_applied'], '%Y-%m-%d')
                    if app_date >= cutoff_date:
                        recent_apps.append(app)
                except ValueError:
                    continue
        
        return recent_apps
    
    def get_upcoming_interviews(self) -> List[Dict]:
        """Get applications with upcoming interviews"""
        interview_apps = []
        
        for app in self.applications:
            if app['status'] in ['Interview Scheduled', 'Interview Completed']:
                interview_apps.append(app)
        
        return interview_apps

if __name__ == "__main__":
    # Test the application tracker
    tracker = ApplicationTracker()
    
    if tracker.initialize():
        print("Application Tracker initialized successfully!")
        
        # Sync internships from GitHub
        new_count = tracker.sync_internships_from_github()
        print(f"Synced {new_count} new internship opportunities")
        
        # Get statistics
        stats = tracker.get_statistics()
        print(f"Total applications: {stats['total_applications']}")
        print(f"Applied: {stats['applied_count']}")
        print(f"Interviews: {stats['interview_count']}")
        print(f"Accepted: {stats['accepted_count']}")
        
        # Export to CSV
        csv_file = tracker.export_to_csv()
        if csv_file:
            print(f"Exported applications to {csv_file}")
    else:
        print("Failed to initialize Application Tracker")
