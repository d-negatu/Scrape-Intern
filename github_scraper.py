import requests
import re
from bs4 import BeautifulSoup
import pandas as pd
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GitHubInternshipScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def fetch_readme_content(self) -> str:
        """Fetch the README content from GitHub repository"""
        try:
            response = self.session.get("https://raw.githubusercontent.com/SimplifyJobs/Summer2026-Internships/dev/README.md")
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.error(f"Error fetching README content: {e}")
            return ""
    
    def parse_internship_data(self, content: str) -> List[Dict]:
        """Parse internship data from README markdown content"""
        internships = []
        
        # Split content into sections
        sections = content.split('## ')
        
        print(f"Found {len(sections)} sections when splitting by '## '")
        
        # Debug: print section headers to find Software Engineering
        for i, section in enumerate(sections):
            first_line = section.split('\n')[0].strip()
            if 'Software' in first_line or 'Engineering' in first_line:
                print(f"Section {i}: '{first_line[:100]}...'")
        
        for section in sections:
            if 'Software Engineering Internship Roles' in section:
                print(f"Processing section: {section.split('\n')[0][:50]}...")
                
                # Print the first 50 lines of the section to see formatting
                print("=" * 60)
                print("SOFTWARE ENGINEERING SECTION CONTENT:")
                print("=" * 60)
                lines = section.split('\n')
                for i, line in enumerate(lines[:50]):
                    print(f"{i:3d}: {line}")
                print("=" * 60)
                print(f"Total lines in section: {len(lines)}")
                print("=" * 60)
                
                internships.extend(self._parse_section(section))
        
        return internships
    
    def _parse_section(self, section: str) -> List[Dict]:
        """Parse a specific section of the README"""
        internships = []
        
        # Use BeautifulSoup to parse HTML table
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(section, 'html.parser')
        
        # Find the table
        table = soup.find('table')
        if not table:
            print("No HTML table found in section")
            return internships
        
        # Find all table rows (skip header)
        rows = table.find_all('tr')[1:]  # Skip header row
        
        print(f"Found {len(rows)} table rows")
        
        for i, row in enumerate(rows):
            cells = row.find_all('td')
            if len(cells) >= 4:  # Need at least Company, Role, Location, Application
                internship = self._parse_html_row(cells)
                if internship:
                    print(f"  -> Found internship: {internship['company']} - {internship['role']}")
                    internships.append(internship)
                else:
                    print(f"  -> Failed to parse row {i}")
        
        print(f"Section returned {len(internships)} internships")
        return internships
    
    def _parse_html_row(self, cells) -> Dict:
        """Parse a single HTML table row"""
        try:
            if len(cells) < 4:
                return None
            
            # Extract company name (from first cell)
            company_cell = cells[0]
            company_link = company_cell.find('a')
            if company_link:
                company = company_link.get_text().strip()
            else:
                company = company_cell.get_text().strip()
            
            # Skip rows that are continuations (marked with ↳)
            if company == '↳':
                return None
            
            # Extract role (from second cell)
            role = cells[1].get_text().strip()
            
            # Extract location (from third cell)
            location = cells[2].get_text().strip()
            
            # Extract application URL (from fourth cell)
            app_cell = cells[3]
            app_link = app_cell.find('a')
            application_url = app_link.get('href') if app_link else ''
            
            # Extract simplify URL (second link in application cell)
            simplify_link = app_cell.find_all('a')
            simplify_url = simplify_link[1].get('href') if len(simplify_link) > 1 else ''
            
            return {
                'company': company,
                'role': role,
                'location': location,
                'application_url': application_url,
                'simplify_url': simplify_url,
                'status': 'Not Applied',
                'date_applied': '',
                'notes': '',
                'last_updated': ''
            }
            
        except Exception as e:
            logger.error(f"Error parsing HTML row: {e}")
            return None
    
    def _parse_table_row(self, row: str) -> Dict:
        """Parse a single table row from the markdown"""
        try:
            # Split by pipe and clean up
            cells = [cell.strip() for cell in row.split('|')]
            
            if len(cells) < 4:
                return None
            
            # Extract company name (remove markdown links)
            company_cell = cells[1]
            company_match = re.search(r'\*\*([^*]+)\*\*', company_cell)
            company = company_match.group(1) if company_match else company_cell
            
            # Extract role
            role = cells[2]
            
            # Extract location
            location = cells[3]
            
            # Extract application URLs
            application_url = ""
            simplify_url = ""
            
            if len(cells) > 4:
                url_cell = cells[4]
                # Extract Apply and Simplify URLs
                apply_match = re.search(r'\[Apply\]\(([^)]+)\)', url_cell)
                simplify_match = re.search(r'\[Simplify\]\(([^)]+)\)', url_cell)
                
                if apply_match:
                    application_url = apply_match.group(1)
                if simplify_match:
                    simplify_url = simplify_match.group(1)
            
            return {
                'company': company,
                'role': role,
                'location': location,
                'application_url': application_url,
                'simplify_url': simplify_url,
                'status': 'Not Applied',
                'date_applied': '',
                'notes': '',
                'last_updated': ''
            }
            
        except Exception as e:
            logger.error(f"Error parsing row: {row[:100]}... Error: {e}")
            return None
    
    def get_all_internships(self) -> List[Dict]:
        """Get all internship opportunities from the repository"""
        logger.info("Fetching internship data from GitHub repository...")
        content = self.fetch_readme_content()
        
        # Print content to see what we're getting
        print("=" * 50)
        print("FETCHED CONTENT:")
        print("=" * 50)
        print(content[:2000])  # Print first 2000 characters
        print("=" * 50)
        print(f"Total content length: {len(content)} characters")
        print("=" * 50)
        
        if not content:
            logger.error("Failed to fetch content from GitHub")
            return []
        
        internships = self.parse_internship_data(content)
        logger.info(f"Found {len(internships)} internship opportunities")
        
        return internships
    
    def save_to_csv(self, internships: List[Dict], filename: str = "internships.csv"):
        """Save internships data to CSV file"""
        if not internships:
            logger.warning("No internships to save")
            return
        
        df = pd.DataFrame(internships)
        df.to_csv(filename, index=False)
        logger.info(f"Saved {len(internships)} internships to {filename}")

if __name__ == "__main__":
    scraper = GitHubInternshipScraper()
    internships = scraper.get_all_internships()
    
    if internships:
        scraper.save_to_csv(internships)
        print(f"Successfully scraped {len(internships)} internship opportunities!")
    else:
        print("No internships found or error occurred during scraping.")
