"""
Airtable integration for job listings output
"""
import logging
from typing import List, Dict, Any
from pyairtable import Api
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class AirtableClient:
    """Client for interacting with Airtable API"""
    
    def __init__(self, api_key: str, base_id: str, table_name: str):
        self.api = Api(api_key)
        self.base_id = base_id
        self.table_name = table_name
        self.table = self.api.table(base_id, table_name)
    
    
    def create_job_records(self, jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Create job records in Airtable
        
        Args:
            jobs: List of job dictionaries with keys:
                - title: Job title from search result
                - apply_url: URL to apply
                - source: Source name (e.g., "Lever (web)")
        
        Returns:
            List of created records
        """
        records: List[Dict[str, Any]] = []
        
        for job in jobs:
            # Prepare Airtable record fields (pyairtable v3 expects raw field dicts)
            # Format date in Airtable-friendly format (YYYY-MM-DD)
            date_found_str = datetime.now().strftime('%Y-%m-%d')

            record_data: Dict[str, Any] = {
                "Title": job.get("title", ""),  # Just the page title from the scraper
                "URL": job.get("apply_url", ""),
                "Date Found": date_found_str,  # Add the date when this job was found
            }

            # Industry classification removed - no longer used
            
            # Add status field for checklist (single select)
            record_data["Status"] = "New"
            
            records.append(record_data)
        
        try:
            # Batch create records (Airtable allows up to 10 records per batch)
            batch_size = 10
            created_records = []
            
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]
                # pyairtable v3: pass list of field dicts directly
                result = self.table.batch_create(batch)
                created_records.extend(result)
                logger.info(f"Created {len(result)} records in Airtable")
            
            return created_records
            
        except Exception as e:
            logger.error(f"Error creating Airtable records: {e}")
            raise
    
    def get_existing_jobs(self, apply_urls: List[str]) -> List[str]:
        """
        Get existing job URLs to avoid duplicates
        
        Args:
            apply_urls: List of apply URLs to check
            
        Returns:
            List of URLs that already exist in Airtable
        """
        try:
            # Get all records from the table
            all_records = self.table.all()
            existing_urls = []
            
            for record in all_records:
                apply_url = record.get("fields", {}).get("URL", "")
                if apply_url in apply_urls:
                    existing_urls.append(apply_url)
            
            return existing_urls
            
        except Exception as e:
            logger.error(f"Error checking existing jobs: {e}")
            return []
    
    def update_job_status(self, record_id: str, status: str) -> bool:
        """
        Update job status in Airtable
        
        Args:
            record_id: Airtable record ID
            status: New status (e.g., "Applied", "Rejected", "Interview")
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.table.update(record_id, {"Status": status})
            return True
        except Exception as e:
            logger.error(f"Error updating job status: {e}")
            return False
