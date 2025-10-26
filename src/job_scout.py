"""
Main Job Scout agent orchestrator
"""
import logging
import yaml
from typing import List, Dict, Any, Optional
from pathlib import Path

from .scrapers.web_search_scraper import WebSearchScraper
from .utils.airtable_client import AirtableClient
from .utils.state import write_last_run

logger = logging.getLogger(__name__)


class JobScout:
    """Main Job Scout agent for searching and collecting job listings"""
    
    def __init__(self, config_path: str):
        """
        Initialize Job Scout with configuration
        
        Args:
            config_path: Path to configuration YAML file
        """
        self.config = self._load_config(config_path)
        self.scrapers = self._initialize_scrapers()
        self.airtable_client = self._initialize_airtable()
        
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
            return config
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            raise
    
    def _initialize_scrapers(self) -> List[Any]:
        """Initialize web search scraper (consolidated approach)"""
        scrapers = []
        search_settings = self.config.get("search_settings", {})
        delay = search_settings.get("delay_between_requests", 1.0)
        
        # Use only web search scraper for all job sources
        ws_cfg = self.config.get("web_search", {})
        serp_key = ws_cfg.get("api_key")
        sites = ws_cfg.get("sites", [])
        
        if serp_key and sites:
            try:
                scrapers.append(WebSearchScraper(serp_key, delay, sites))
                logger.info(f"Web search scraper enabled (SerpAPI) - searching {len(sites)} sites: {', '.join(sites)}")
            except Exception as e:
                logger.warning(f"Failed to init web search scraper: {e}")
        else:
            logger.warning("Web search scraper not configured - no job sources available")

        return scrapers
    
    def _initialize_airtable(self) -> Optional[AirtableClient]:
        """Initialize Airtable client if configured"""
        airtable_config = self.config.get("airtable", {})
        api_key = airtable_config.get("api_key", "")
        base_id = airtable_config.get("base_id", "")
        table_name = airtable_config.get("table_name", "Job Listings")
        
        if api_key and base_id and api_key != "YOUR_AIRTABLE_API_KEY":
            return AirtableClient(api_key, base_id, table_name)
        else:
            logger.warning("Airtable not configured or using placeholder values")
            return None

    
    def search_jobs(self, lookback_days: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Search for jobs across all enabled sources
        
        Returns:
            List of all found jobs
        """
        all_jobs = []
        target_roles = self.config.get("target_roles", [])
        target_locations = self.config.get("target_locations", [])
        max_results = self.config.get("search_settings", {}).get("max_results_per_source", 50)
        
        logger.info(f"Starting job search for roles: {target_roles}")
        logger.info(f"Target locations: {target_locations}")
        logger.info(f"Using {len(self.scrapers)} scrapers")
        
        for scraper in self.scrapers:
            try:
                logger.info(f"Searching {scraper.name}...")
                jobs = scraper.search_jobs(target_roles, target_locations, max_results, lookback_days)
                logger.info(f"Found {len(jobs)} jobs from {scraper.name}")
                # No data enhancement needed - using simple title and date extraction
                
                all_jobs.extend(jobs)
                
            except Exception as e:
                logger.error(f"Error searching {scraper.name}: {e}")
                continue
        
        # Remove duplicates based on apply_url
        unique_jobs = self._remove_duplicates(all_jobs)
        logger.info(f"Total unique jobs found: {len(unique_jobs)}")
        
        # Apply lookback filter if requested
        if lookback_days is not None:
            try:
                unique_jobs = [j for j in unique_jobs if int(j.get("days_ago", 9999)) <= lookback_days]
            except Exception:
                pass
        return unique_jobs
    
    def _remove_duplicates(self, jobs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate jobs based on apply_url"""
        seen_urls = set()
        unique_jobs = []
        
        for job in jobs:
            apply_url = job.get("apply_url", "")
            if apply_url and apply_url not in seen_urls:
                seen_urls.add(apply_url)
                unique_jobs.append(job)
        
        return unique_jobs
    
    def save_to_airtable(self, jobs: List[Dict[str, Any]]) -> bool:
        """
        Save jobs to Airtable
        
        Args:
            jobs: List of job dictionaries
            
        Returns:
            True if successful, False otherwise
        """
        if not self.airtable_client:
            logger.error("Airtable client not initialized")
            return False
        
        if not jobs:
            logger.warning("No jobs to save")
            return False
        
        try:
            # Check for existing jobs to avoid duplicates
            apply_urls = [job.get("apply_url", "") for job in jobs if job.get("apply_url")]
            existing_urls = self.airtable_client.get_existing_jobs(apply_urls)
            
            # Filter out existing jobs
            new_jobs = [job for job in jobs if job.get("apply_url") not in existing_urls]
            
            if not new_jobs:
                logger.info("All jobs already exist in Airtable")
                return True
            
            logger.info(f"Saving {len(new_jobs)} new jobs to Airtable")
            created_records = self.airtable_client.create_job_records(new_jobs)
            
            logger.info(f"Successfully created {len(created_records)} records in Airtable")
            return True
            
        except Exception as e:
            logger.error(f"Error saving to Airtable: {e}")
            return False
    
    def run(self, lookback_days: Optional[int] = None) -> bool:
        """
        Run the complete job search and save process
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Search for jobs
            jobs = self.search_jobs(lookback_days)
            
            if not jobs:
                logger.warning("No jobs found")
                return False
            
            # Save to Airtable
            success = self.save_to_airtable(jobs)
            
            if success:
                logger.info("Job search completed successfully")
                # Update last run timestamp for scheduling
                write_last_run()
            else:
                logger.error("Failed to save jobs to Airtable")
            
            return success
            
        except Exception as e:
            logger.error(f"Error running job search: {e}")
            return False
