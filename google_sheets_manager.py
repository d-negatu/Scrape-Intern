import os
import pickle
from datetime import datetime
from typing import List, Dict, Optional
import logging

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config import (
    GOOGLE_SHEETS_CREDENTIALS_FILE,
    GOOGLE_SHEETS_TOKEN_FILE,
    SPREADSHEET_ID,
    SHEET_NAME,
    HEADERS,
    APPLICATION_STATUSES
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoogleSheetsManager:
    def __init__(self):
        self.service = None
        self.spreadsheet_id = SPREADSHEET_ID
        self.sheet_name = SHEET_NAME
        self.scopes = ['https://www.googleapis.com/auth/spreadsheets']
        
    def authenticate(self) -> bool:
        """Authenticate with Google Sheets API"""
        creds = None
        
        # Check if token file exists
        if os.path.exists(GOOGLE_SHEETS_TOKEN_FILE):
            creds = Credentials.from_authorized_user_file(GOOGLE_SHEETS_TOKEN_FILE, self.scopes)
        
        # If there are no valid credentials, request authorization
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(GOOGLE_SHEETS_CREDENTIALS_FILE):
                    logger.error(f"Credentials file not found: {GOOGLE_SHEETS_CREDENTIALS_FILE}")
                    logger.error("Please download your credentials.json file from Google Cloud Console")
                    return False
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    GOOGLE_SHEETS_CREDENTIALS_FILE, self.scopes)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(GOOGLE_SHEETS_TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
        
        try:
            self.service = build('sheets', 'v4', credentials=creds)
            logger.info("Successfully authenticated with Google Sheets API")
            return True
        except Exception as e:
            logger.error(f"Error building Google Sheets service: {e}")
            return False
    
    def create_spreadsheet(self, title: str = "Job Applications Tracker") -> Optional[str]:
        """Create a new spreadsheet"""
        try:
            spreadsheet = {
                'properties': {
                    'title': title
                },
                'sheets': [{
                    'properties': {
                        'title': self.sheet_name,
                        'gridProperties': {
                            'rowCount': 1000,
                            'columnCount': len(HEADERS)
                        }
                    }
                }]
            }
            
            spreadsheet = self.service.spreadsheets().create(body=spreadsheet).execute()
            spreadsheet_id = spreadsheet.get('spreadsheetId')
            
            # Add headers
            self._add_headers(spreadsheet_id)
            
            logger.info(f"Created new spreadsheet: {spreadsheet_id}")
            logger.info(f"Spreadsheet URL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
            
            return spreadsheet_id
            
        except HttpError as error:
            logger.error(f"Error creating spreadsheet: {error}")
            return None
    
    def _add_headers(self, spreadsheet_id: str):
        """Add headers to the spreadsheet"""
        try:
            # Prepare header values
            header_values = [HEADERS]
            
            # Update the spreadsheet with headers
            body = {
                'values': header_values
            }
            
            result = self.service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=f'{self.sheet_name}!A1',
                valueInputOption='RAW',
                body=body
            ).execute()
            
            logger.info("Headers added successfully")
            
        except HttpError as error:
            logger.error(f"Error adding headers: {error}")
    
    def add_internship(self, internship: Dict) -> bool:
        """Add a single internship to the spreadsheet"""
        if not self.service or not self.spreadsheet_id:
            logger.error("Google Sheets service not initialized")
            return False
        
        try:
            # Prepare row data
            row_data = [
                internship.get('company', ''),
                internship.get('role', ''),
                internship.get('location', ''),
                internship.get('application_url', ''),
                internship.get('simplify_url', ''),
                internship.get('status', 'Not Applied'),
                internship.get('date_applied', ''),
                internship.get('notes', ''),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ]
            
            # Append the row
            body = {
                'values': [row_data]
            }
            
            result = self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f'{self.sheet_name}!A:I',
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            logger.info(f"Added internship: {internship.get('company')} - {internship.get('role')}")
            return True
            
        except HttpError as error:
            logger.error(f"Error adding internship: {error}")
            return False
    
    def add_multiple_internships(self, internships: List[Dict]) -> int:
        """Add multiple internships to the spreadsheet"""
        if not self.service or not self.spreadsheet_id:
            logger.error("Google Sheets service not initialized")
            return 0
        
        try:
            # Prepare batch data
            rows_data = []
            for internship in internships:
                row_data = [
                    internship.get('company', ''),
                    internship.get('role', ''),
                    internship.get('location', ''),
                    internship.get('application_url', ''),
                    internship.get('simplify_url', ''),
                    internship.get('status', 'Not Applied'),
                    internship.get('date_applied', ''),
                    internship.get('notes', ''),
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                ]
                rows_data.append(row_data)
            
            # Batch update
            body = {
                'values': rows_data
            }
            
            result = self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f'{self.sheet_name}!A:I',
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            logger.info(f"Added {len(internships)} internships to spreadsheet")
            return len(internships)
            
        except HttpError as error:
            logger.error(f"Error adding multiple internships: {error}")
            return 0
    
    def update_application_status(self, row_index: int, status: str, notes: str = "") -> bool:
        """Update application status for a specific row"""
        if not self.service or not self.spreadsheet_id:
            logger.error("Google Sheets service not initialized")
            return False
        
        try:
            # Update status (column F) and notes (column H) and last updated (column I)
            updates = [
                {
                    'range': f'{self.sheet_name}!F{row_index}',
                    'values': [[status]]
                },
                {
                    'range': f'{self.sheet_name}!H{row_index}',
                    'values': [[notes]]
                },
                {
                    'range': f'{self.sheet_name}!I{row_index}',
                    'values': [[datetime.now().strftime('%Y-%m-%d %H:%M:%S')]]
                }
            ]
            
            if status == 'Applied':
                # Also update date applied (column G)
                updates.append({
                    'range': f'{self.sheet_name}!G{row_index}',
                    'values': [[datetime.now().strftime('%Y-%m-%d')]]
                })
            
            body = {
                'valueInputOption': 'RAW',
                'data': updates
            }
            
            result = self.service.spreadsheets().values().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body=body
            ).execute()
            
            logger.info(f"Updated application status for row {row_index}")
            return True
            
        except HttpError as error:
            logger.error(f"Error updating application status: {error}")
            return False
    
    def get_all_applications(self) -> List[Dict]:
        """Get all applications from the spreadsheet"""
        if not self.service or not self.spreadsheet_id:
            logger.error("Google Sheets service not initialized")
            return []
        
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=f'{self.sheet_name}!A:I'
            ).execute()
            
            values = result.get('values', [])
            
            if not values:
                return []
            
            # Skip header row
            applications = []
            for i, row in enumerate(values[1:], start=2):  # Start from row 2 (skip header)
                if len(row) >= len(HEADERS):
                    application = {
                        'row_index': i,
                        'company': row[0] if len(row) > 0 else '',
                        'role': row[1] if len(row) > 1 else '',
                        'location': row[2] if len(row) > 2 else '',
                        'application_url': row[3] if len(row) > 3 else '',
                        'simplify_url': row[4] if len(row) > 4 else '',
                        'status': row[5] if len(row) > 5 else '',
                        'date_applied': row[6] if len(row) > 6 else '',
                        'notes': row[7] if len(row) > 7 else '',
                        'last_updated': row[8] if len(row) > 8 else ''
                    }
                    applications.append(application)
            
            return applications
            
        except HttpError as error:
            logger.error(f"Error getting applications: {error}")
            return []
    
    def get_spreadsheet_url(self) -> str:
        """Get the URL of the current spreadsheet"""
        if self.spreadsheet_id:
            return f"https://docs.google.com/spreadsheets/d/{self.spreadsheet_id}"
        return ""

if __name__ == "__main__":
    # Test the Google Sheets manager
    manager = GoogleSheetsManager()
    
    if manager.authenticate():
        print("Authentication successful!")
        
        # Create a test spreadsheet if none exists
        if not SPREADSHEET_ID:
            spreadsheet_id = manager.create_spreadsheet()
            if spreadsheet_id:
                print(f"Created new spreadsheet: {spreadsheet_id}")
                print(f"Update your .env file with: SPREADSHEET_ID={spreadsheet_id}")
        else:
            print(f"Using existing spreadsheet: {SPREADSHEET_ID}")
            print(f"Spreadsheet URL: {manager.get_spreadsheet_url()}")
    else:
        print("Authentication failed!")
