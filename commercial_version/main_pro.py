"""
HH.ru Job Scraper PRO - Commercial Version
"""

import sys
import os
import argparse
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from license.license_manager import LicenseManager
from license.demo_limiter import DemoLimiter
from core.scraper import HHScraperPro
from utils.exporter import Exporter

def setup_logging():
    """Настройка логирования"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/scraper.log'),
            logging.StreamHandler()
        ]
    )

def show_banner():
    """Показать баннер"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║     HH.ru Job Scraper PRO - Commercial Version v1.0      ║
║           Professional Vacancy Parser for HR             ║
╚═══════════════════════════════════════════════════════════╝
    """)

def activate_license():
    """Активация лицензии"""
    print("\n🔑 License Activation")
    print("=" * 50)
    
    key = input("Enter your license key (or press Enter for demo): ").strip()
    
    if key:
        license_manager = LicenseManager()
        if license_manager.check_license(key):
            print("✓ License activated successfully!")
            return license_manager
        else:
            print("✗ Invalid license key")
            return None
    else:
        print("ℹ Running in DEMO mode")
        license_manager = LicenseManager()
        license_manager.generate_demo_key()
        return license_manager

def main():
    show_banner()
    
    setup_logging()
    
    license_manager = activate_license()
    if not license_manager:
        license_manager = LicenseManager()
        license_manager.check_license()
    
    license_manager.show_license_info()
    
    demo_limiter = DemoLimiter(license_manager)
    
    if demo_limiter.is_demo:
        info = demo_limiter.get_demo_info()
        print(f"\n📊 Demo limits:")
        print(f"   Max pages: {info['max_pages']}")
        print(f"   Max jobs: {info['max_jobs']}")
        print(f"   Export: {'❌ Disabled' if not demo_limiter.export_enabled else '✅ Enabled'}")
        print()
    
    parser = argparse.ArgumentParser(description="HH.ru Job Scraper PRO")
    parser.add_argument("--search", default="python", help="Search query")
    parser.add_argument("--pages", type=int, default=5, help="Number of pages")
    parser.add_argument("--format", default="xlsx", choices=["csv", "json", "xlsx"], 
                       help="Export format")
    parser.add_argument("--license", help="License key for activation")
    
    args = parser.parse_args()
    
    if args.license:
        license_manager.check_license(args.license)
    
    print(f"\n🔍 Searching for '{args.search}' jobs...")
    print(f"📄 Parsing up to {args.pages} pages...")
    
    scraper = HHScraperPro(license_manager, demo_limiter)
    jobs = scraper.scrape(search_text=args.search, pages=args.pages)
    
    if not jobs:
        print("❌ No jobs found!")
        return
    
    print(f"\n✅ Found {len(jobs)} jobs")
    
    stats = scraper.get_stats()
    if stats:
        print(f"\n📊 Quick Stats:")
        print(f"   Total: {stats['total_jobs']} jobs")
        print(f"   Companies: {stats['unique_companies']}")
        print(f"   Top skills: {list(stats['top_skills'].keys())[:3]}")
    
    exporter = Exporter(demo_limiter)
    
    if args.format == "xlsx" and not demo_limiter.is_demo:
        exporter.save_to_xlsx(jobs, f"jobs_{args.search}.xlsx")
    elif args.format == "csv":
        exporter.save_to_csv(jobs, f"jobs_{args.search}.csv")
    elif args.format == "json":
        exporter.save_to_json(jobs, f"jobs_{args.search}.json")
    
    print("\n✨ Done!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        print(f"\n❌ Error: {e}")
        print("📧 Please report this error: your@email.com")
        sys.exit(1)