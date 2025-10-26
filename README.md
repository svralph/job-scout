# Job Scout 🚀

An automated job search tool that finds Product Manager positions using Google search across major ATS platforms (Greenhouse, Lever, Ashby, Workday, Dover) and saves results to Airtable for easy tracking.

## Features

- **Google Search Integration**: Uses SerpAPI to search job sites with targeted queries
- **Smart Site Targeting**: Searches specific ATS platforms with role and location combinations
- **Airtable Integration**: Direct output to Airtable for job tracking and status management
- **Duplicate Prevention**: Avoids saving duplicate job listings based on URL
- **Automated Scheduling**: Optional daily runs via macOS LaunchAgent
- **Flexible Lookback**: Search jobs from the last N days

## Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd /path/to/job-scout

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure APIs

#### SerpAPI (Required)
1. Sign up at https://serpapi.com/
2. Get your API key from the dashboard
3. Update `config.yaml`:
   ```yaml
   web_search:
     api_key: "your_serpapi_key_here"
   ```

#### Airtable (Required)
1. Create an Airtable base with a table (e.g., "Extract")
2. Add these fields to your table:
   - `Title` (Single line text)
   - `URL` (URL)
   - `Date Found` (Date)
   - `Status` (Single select: New, Applied, Rejected, Interview)

3. Get your credentials:
   - API Key: https://airtable.com/create/tokens
   - Base ID: Found in your base URL (starts with "app")

4. Update `config.yaml`:
   ```yaml
   airtable:
     api_key: "your_airtable_api_key"
     base_id: "your_base_id"
     table_name: "Extract"
   ```

### 3. Run Job Search

```bash
# Activate virtual environment
source venv/bin/activate

# Run the job search
python main.py

# Test without saving to Airtable
python main.py --dry-run

# Search last 7 days
python main.py --lookback-days 7

# Auto lookback (7 days first run, then 1 day)
python main.py --auto-lookback

# Verbose logging
python main.py --verbose
```

## Configuration

Edit `config.yaml` to customize your search:

```yaml

# Target roles to search for
target_roles:
  - "[Title goes here e.g. Senior Product Manager, Firmware Engineer, etc.]"
  - "[Alt Title]"
  - "[Alt Title]"

# Target locations to search for
target_locations:
  - "[name of location e.g. San Francisco, CA]"
  - "[name of location e.g. New York, NY]"
  - "[name of location e.g. Seattle, WA]"
  - "[name of location e.g. Remote]"

# Airtable configuration
airtable:
  api_key: "YOUR_AIRTABLE_API_KEY"
  base_id: "YOUR_BASE_ID"
  table_name: "Extract"

# Web search configuration
web_search:
  provider: "serpapi"
  api_key: "YOUR_SERPAPI_KEY"
  sites:
    - "lever.co"
    - "greenhouse.io"
    - "ashbyhq.com"
    - "myworkdayjobs.com"
    - "dover.com"

# Search settings
search_settings:
  max_results_per_source: 50
  delay_between_requests: 1  # seconds
  timeout: 30  # seconds
```

## How It Works

Job Scout performs targeted Google searches using queries like:
- `site:greenhouse.io "Product Manager" "San Francisco"`
- `site:lever.co "Product Manager" "Remote"`
- `site:ashbyhq.com "Senior Product Manager" "New York"`

For each search result, it extracts:
- **Title**: Job title from the search result
- **URL**: Direct link to the job posting
- **Date Found**: When the job was discovered by Job Scout

## Automated Scheduling (macOS)

Set up daily automated runs at 8 AM:

### 1. Configure LaunchAgent

```bash
# Copy the plist file to LaunchAgents directory
cp com.example.jobscout.plist ~/Library/LaunchAgents/

# Edit the file to update paths
nano ~/Library/LaunchAgents/com.example.jobscout.plist
```

Update these paths in the plist file:
- `/path/to/your/job-scout/venv/bin/python` → Your actual venv path
- `/path/to/your/job-scout` → Your actual project path

### 2. Load the LaunchAgent

```bash
# Load the service
launchctl load ~/Library/LaunchAgents/com.example.jobscout.plist

# Check if it's loaded
launchctl list | grep jobscout
```

### 3. Uninstall (if needed)

```bash
# Unload the service
launchctl unload ~/Library/LaunchAgents/com.example.jobscout.plist

# Remove the file
rm ~/Library/LaunchAgents/com.example.jobscout.plist
```

## Usage Examples

### Basic Search
```bash
python main.py
```

### Search Last 3 Days
```bash
python main.py --lookback-days 3
```

### Test Run (No Airtable Save)
```bash
python main.py --dry-run --verbose
```

### Auto Lookback Mode
```bash
# First run: searches last 7 days
# Subsequent runs: searches last 1 day
python main.py --auto-lookback
```

## Output Format

Jobs are saved to Airtable with these fields:

| Field | Description | Example |
|-------|-------------|---------|
| URL | Direct link to job posting | "https://jobs.lever.co/company/..." |
| Title | Job title from search result | "Senior Product Manager - Growth" |
| Date Found | When Job Scout found it | "2024-01-15" |
| Status | Application tracking | "New" (default) |

## Troubleshooting

### Common Issues

1. **API Authentication Error**
   - Verify your SerpAPI and Airtable keys in `config.yaml`
   - Ensure API keys have proper permissions

2. **No Jobs Found**
   - Check that your target roles and locations are spelled correctly
   - Try running with `--verbose` to see detailed logs
   - Use `--dry-run` to test without saving

3. **Airtable Field Errors**
   - Ensure your Airtable table has the required fields: Title, URL, Date Found, Status
   - Check that field names match exactly (case-sensitive)

4. **Rate Limiting**
   - Increase `delay_between_requests` in config
   - Reduce `max_results_per_source`

5. **LaunchAgent Not Running**
   - Check logs: `tail -f job_scout.launchd.log`
   - Verify paths in the plist file are absolute and correct
   - Ensure virtual environment is activated in the plist

### Logs

- Application logs: `job_scout.log`
- LaunchAgent logs: `job_scout.launchd.log` and `job_scout.launchd.err.log`

## Project Structure

```
job-scout/
├── main.py                 # CLI entry point
├── config.yaml            # Configuration file
├── requirements.txt       # Python dependencies
├── com.example.jobscout.plist  # LaunchAgent config
├── src/
│   ├── job_scout.py       # Main orchestrator
│   ├── scrapers/
│   │   ├── web_search_scraper.py  # Google search via SerpAPI
│   │   └── base_scraper.py        # Base scraper class
│   └── utils/
│       ├── airtable_client.py     # Airtable API client
│       ├── date_utils.py          # Date parsing utilities
│       └── state.py               # State management
└── venv/                  # Virtual environment
```

## API Costs

- **SerpAPI**: ~$0.001 per search (100 free searches/month)
- **Airtable**: Free tier includes 1,200 records/base

For typical usage (daily runs with 50 results), monthly costs are minimal.

## Contributing

To extend Job Scout:

1. **Add new job sites**: Update the `sites` list in `config.yaml`
2. **Modify search logic**: Edit `src/scrapers/web_search_scraper.py`
3. **Change output format**: Modify `src/utils/airtable_client.py`
4. **Add new scrapers**: Create new classes inheriting from `BaseScraper`

## License

MIT License - feel free to modify and distribute as needed.

