"""
Запуск веб-интерфейса для HH.ru Job Scraper PRO
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from license.license_manager import LicenseManager
from license.demo_limiter import DemoLimiter

def main():
    """Запуск веб-интерфейса"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║     HH.ru Job Scraper PRO - Web Interface v1.0           ║
║           Starting web server...                         ║
╚═══════════════════════════════════════════════════════════╝
    """)
    
    license_manager = LicenseManager()
    license_manager.check_license()
    demo_limiter = DemoLimiter(license_manager)
    
    if demo_limiter.is_demo:
        print("⚠️  Running in DEMO mode")
        print("💡 Upgrade to PRO for unlimited features")
        
    else:
        print("✅ PRO version activated\n")
    
    print("🌐 Web interface available at: http://localhost:5000")
    print("📊 Open this URL in your browser")
    print("Press Ctrl+C to stop\n")
    
    try:
        from gui.web_interface import run_web_interface
        run_web_interface(port=5000)
    except ImportError as e:
        print(f"❌ Error importing web interface: {e}")
        print("💡 Make sure you have installed all dependencies:")
        print("   pip install -r requirements_pro.txt")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)