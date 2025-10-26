"""
Generic web search scraper using SerpAPI for site:domain queries.
"""
import logging
from typing import List, Dict, Any
from urllib.parse import urlparse

from ..utils.date_utils import calculate_days_ago, parse_flexible_date

logger = logging.getLogger(__name__)


class WebSearchScraper:
    def __init__(self, serpapi_key: str, delay: float = 1.0, sites: list[str] | None = None):
        from serpapi import GoogleSearch  # lazy import
        self.GoogleSearch = GoogleSearch
        self.api_key = serpapi_key
        self.delay = delay
        self.sites = sites or []
        self.name = "WebSearch"

    def search_jobs(self, roles: List[str], locations: List[str], max_results: int = 30, lookback_days: int = None) -> List[Dict[str, Any]]:
        # Create specific site searches with role and location combinations
        queries = []
        
        # Map locations to search terms
        location_mapping = {
            "San Francisco, CA": "California",
            "New York, NY": "New York", 
            "Seattle, WA": "Seattle",
            "Remote": "Remote"
        }
        
        # Create targeted searches for each site
        for site in self.sites:
            for role in roles:
                for loc in locations:
                    search_location = location_mapping.get(loc, loc)
                    query = f'site:{site} "{role}" "{search_location}"'
                    queries.append(query)

        results: List[Dict[str, Any]] = []
        seen_urls = set()

        for q in queries:
            try:
                params = {
                    "engine": "google",
                    "q": q,
                    "api_key": self.api_key,
                    "num": 10,
                    "hl": "en",
                }
                
                # Add time filter for recent results if lookback_days is specified
                if lookback_days is not None:
                    if lookback_days <= 1:
                        params["tbs"] = "qdr:d"  # Past day
                        time_filter = "past day"
                    elif lookback_days <= 7:
                        params["tbs"] = "qdr:w"  # Past week
                        time_filter = "past week"
                    elif lookback_days <= 30:
                        params["tbs"] = "qdr:m"  # Past month
                        time_filter = "past month"
                    else:
                        params["tbs"] = "qdr:y"  # Past year
                        time_filter = "past year"
                    
                    logger.debug(f"Applying time filter: {time_filter} for {lookback_days} days lookback")
                search = self.GoogleSearch(params)
                data = search.get_dict()
                
                for item in data.get("organic_results", []):
                    link = item.get("link")
                    if not link or link in seen_urls:
                        continue
                    seen_urls.add(link)
                    
                    # Extract page title from Google search results
                    title = item.get("title", "")
                    
                    # Google search results don't typically include publication dates for job postings
                    # We'll set this to 0 and note that dates aren't available from search results
                    date_raw = ""
                    days_ago = 0
                    
                    # Simple data extraction - just title and date
                    results.append({
                        "title": title,
                        "apply_url": link,
                        "posted_date": date_raw or "",
                        "days_ago": days_ago,
                        "source": self._source_from_url(link),
                    })
                    
                    if len(results) >= max_results:
                        return results
                        
            except Exception as e:
                logger.warning(f"Web search failed for query '{q}': {e}")
                continue

        return results

    def _source_from_url(self, url: str) -> str:
        host = urlparse(url).netloc
        if "lever.co" in host:
            return "Lever (web)"
        if "greenhouse.io" in host:
            return "Greenhouse (web)"
        if "ashbyhq.com" in host:
            return "Ashby (web)"
        if "myworkdayjobs.com" in host or "workday" in host:
            return "Workday (web)"
        return host
    



