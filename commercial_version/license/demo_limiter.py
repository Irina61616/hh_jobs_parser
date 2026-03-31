"""
Ограничения для демо-версии
"""

import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DemoLimiter:
    def __init__(self, license_manager):
        self.license = license_manager
        self.is_demo = license_manager.is_demo
        
        self.max_pages = 1 if self.is_demo else 999
        self.max_jobs = 10 if self.is_demo else 999999
        self.export_enabled = not self.is_demo
        self.analytics_enabled = not self.is_demo
        self.proxy_enabled = not self.is_demo
        self.multi_threading_enabled = not self.is_demo
        
        self.jobs_parsed = 0
        self.start_time = datetime.now()
        
    def can_parse_page(self, page_num):
        """Можно ли парсить страницу"""
        if not self.is_demo:
            return True
        
        if page_num > self.max_pages:
            logger.warning(f"Demo limit reached: only {self.max_pages} page(s) allowed")
            self.show_upgrade_message()
            return False
        
        return True
    
    def can_add_job(self):
        """Можно ли добавить вакансию"""
        if not self.is_demo:
            return True
        
        if self.jobs_parsed >= self.max_jobs:
            logger.warning(f"Demo limit reached: only {self.max_jobs} jobs allowed")
            self.show_upgrade_message()
            return False
        
        self.jobs_parsed += 1
        return True
    
    def can_export(self):
        """Можно ли экспортировать"""
        if not self.export_enabled:
            logger.warning("Export disabled in demo mode")
            self.show_upgrade_message()
            return False
        return True
    
    def can_use_analytics(self):
        """Можно ли использовать аналитику"""
        if not self.analytics_enabled:
            logger.warning("Analytics disabled in demo mode")
            self.show_upgrade_message()
            return False
        return True
    
    def show_upgrade_message(self):
        """Показать сообщение о покупке"""
        print("""
╔══════════════════════════════════════════════════════════╗
║  🚀 Upgrade to PRO for unlimited features!              ║
║                                                          ║
║  PRO Features:                                           ║
║  • Unlimited pages and jobs                             ║
║  • Export to Excel with formatting                      ║
║  • Advanced analytics and statistics                    ║
║  • Multi-threading for faster parsing                   ║
║  • Priority support                                     ║
║                                                          ║
║  Contact: your@email.com | @your_username               ║
╚══════════════════════════════════════════════════════════╝
        """)
    
    def get_demo_info(self):
        """Получить информацию о демо-версии"""
        if not self.is_demo:
            return None
        
        return {
            'max_pages': self.max_pages,
            'max_jobs': self.max_jobs,
            'jobs_parsed': self.jobs_parsed,
            'pages_left': self.max_pages - self.jobs_parsed // 10,
            'time_elapsed': str(datetime.now() - self.start_time)
        }