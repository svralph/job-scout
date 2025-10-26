#!/usr/bin/env python3
"""
Job Scout CLI - AI agent for searching job boards and outputting to Airtable
"""
import logging
import sys
from pathlib import Path
import click
from src.job_scout import JobScout
from src.utils.state import determine_lookback_days

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('job_scout.log')
    ]
)

logger = logging.getLogger(__name__)


@click.command()
@click.option('--config', '-c', 
              default='config.yaml',
              help='Path to configuration file (default: config.yaml)')
@click.option('--verbose', '-v', 
              is_flag=True,
              help='Enable verbose logging')
@click.option('--dry-run', 
              is_flag=True,
              help='Run search without saving to Airtable')
@click.option('--auto-lookback', is_flag=True, help='Auto: 7 days on first run, then 1 day')
@click.option('--lookback-days', type=int, default=None, help='Override lookback window in days')
def main(config: str, verbose: bool, dry_run: bool, auto_lookback: bool, lookback_days: int | None):
    """
    Job Scout - AI agent for searching ATS job boards
    
    Searches Greenhouse, Lever, Ashby, and Workday for Product Manager
    and Strategist roles in San Francisco, New York, Seattle, and Remote locations.
    Outputs results to Airtable for easy tracking and checklist management.
    """
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Check if config file exists
    config_path = Path(config)
    if not config_path.exists():
        click.echo(f"Error: Configuration file '{config}' not found")
        click.echo("Please create a config.yaml file or specify the correct path with --config")
        sys.exit(1)
    
    try:
        # Initialize Job Scout
        click.echo("🚀 Initializing Job Scout...")
        job_scout = JobScout(str(config_path))
        
        # Resolve lookback window
        lookback = determine_lookback_days(auto_lookback, lookback_days)

        if dry_run:
            click.echo("🔍 Running in dry-run mode (no Airtable save)...")
            jobs = job_scout.search_jobs(lookback)
            click.echo(f"✅ Found {len(jobs)} jobs")
            
            # Display sample results
            if jobs:
                click.echo("\n📋 Sample results:")
                for i, job in enumerate(jobs[:5]):
                    click.echo(f"  {i+1}. {job.get('title', 'N/A')} at {job.get('company', 'N/A')}")
                    click.echo(f"     Source: {job.get('source', 'N/A')}")
                    click.echo()
        else:
            # Run full search and save
            click.echo(f"🔍 Searching for jobs (last {lookback} days)...")
            success = job_scout.run(lookback)
            
            if success:
                click.echo("✅ Job search completed successfully!")
                click.echo("📊 Check your Airtable base for the results")
            else:
                click.echo("❌ Job search failed. Check the logs for details.")
                sys.exit(1)
                
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        click.echo(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
