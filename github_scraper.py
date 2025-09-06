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
        
        for section in sections:
            if 'Software Engineering' in section or 'Product Management' in section or 'Data Science' in section:
                internships.extend(self._parse_section(section))
        
        return internships
    
    def _parse_section(self, section: str) -> List[Dict]:
        """Parse a specific section of the README"""
        internships = []
        lines = section.split('\n')
        
        # Skip the header line
        for i, line in enumerate(lines[1:], 1):
            if '|' in line and 'Company' not in line and '---' not in line:
                internship = self._parse_table_row(line)
                if internship:
                    internships.append(internship)
        
        return internships
    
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
