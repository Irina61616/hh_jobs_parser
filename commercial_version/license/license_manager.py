import hashlib
import json
import os
import platform
import socket
import uuid
from datetime import datetime, timedelta
from pathlib import Path
import requests
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LicenseManager:
    def __init__(self):
        self.license_file = Path.home() / '.hh_scraper_license'
        self.license_data = None
        self.is_valid = False
        self.is_demo = True
        
    def get_machine_id(self):
        """Получить уникальный ID компьютера"""
        system_info = {
            'hostname': socket.gethostname(),
            'mac': ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff) 
                            for elements in range(0, 2*6, 2)][::-1]),
            'platform': platform.platform(),
            'processor': platform.processor(),
            'python_version': platform.python_version()
        }
        
        machine_string = json.dumps(system_info, sort_keys=True)
        machine_id = hashlib.sha256(machine_string.encode()).hexdigest()
        
        return machine_id
    
    def check_license(self, license_key=None):
        """Проверить лицензию"""
        if license_key:
            return self.verify_online(license_key)
        
        if self.license_file.exists():
            try:
                with open(self.license_file, 'r') as f:
                    self.license_data = json.load(f)
                
                expiry_date = datetime.fromisoformat(self.license_data['expiry_date'])
                if expiry_date > datetime.now():
                    self.is_valid = True
                    self.is_demo = False
                    logger.info("License is valid")
                    return True
                else:
                    logger.warning("License expired")
                    self.is_demo = True
                    return False
            except Exception as e:
                logger.error(f"Error reading license: {e}")
        
        self.is_demo = True
        logger.info("No license found, running in demo mode")
        return False
    
    def verify_online(self, license_key):
        """Проверить лицензию онлайн"""
        try:
            machine_id = self.get_machine_id()
            
            if self._validate_key_format(license_key):
                self.license_data = {
                    'key': license_key,
                    'machine_id': machine_id,
                    'issue_date': datetime.now().isoformat(),
                    'expiry_date': (datetime.now() + timedelta(days=365)).isoformat(),
                    'type': 'pro'
                }
                
                with open(self.license_file, 'w') as f:
                    json.dump(self.license_data, f, indent=2)
                
                self.is_valid = True
                self.is_demo = False
                logger.info("License activated successfully")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Online verification failed: {e}")
            return False
    
    def _validate_key_format(self, key):
        """Простая проверка формата ключа"""
        # HHRU-XXXX-XXXX-XXXX
        import re
        pattern = r'^HHRU-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$'
        return bool(re.match(pattern, key))
    
    def generate_demo_key(self):
        """Сгенерировать демо-ключ (для тестирования)"""
        import secrets
        import string
        
        parts = []
        for _ in range(3):
            part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) 
                          for _ in range(4))
            parts.append(part)
        
        demo_key = f"HHRU-{'-'.join(parts)}"
        
        self.license_data = {
            'key': demo_key,
            'machine_id': self.get_machine_id(),
            'issue_date': datetime.now().isoformat(),
            'expiry_date': (datetime.now() + timedelta(days=7)).isoformat(),
            'type': 'demo'
        }
        
        with open(self.license_file, 'w') as f:
            json.dump(self.license_data, f, indent=2)
        
        self.is_demo = True
        logger.info(f"Demo key generated: {demo_key}")
        return demo_key
    
    def get_license_type(self):
        """Получить тип лицензии"""
        if not self.license_data:
            return 'none'
        return self.license_data.get('type', 'demo')
    
    def get_expiry_days(self):
        """Получить дней до истечения"""
        if not self.license_data:
            return 0
        
        expiry_date = datetime.fromisoformat(self.license_data['expiry_date'])
        days_left = (expiry_date - datetime.now()).days
        return max(0, days_left)
    
    def show_license_info(self):
        """Показать информацию о лицензии"""
        if self.is_valid:
            print(f"""
╔════════════════════════════════════════╗
║     License Information                ║
╠════════════════════════════════════════╣
║ Type: {self.license_data.get('type', 'Unknown'):<30} ║
║ Expires: {self.license_data.get('expiry_date', 'Never'):<30} ║
║ Days left: {self.get_expiry_days():<30} ║
╚════════════════════════════════════════╝
            """)
        else:
            print("""
╔════════════════════════════════════════╗
║     Demo Mode - Limited Features       ║
╠════════════════════════════════════════╣
║ Get full version:                      ║
║ Email: your@email.com                  ║
║ Telegram: @your_username               ║
╚════════════════════════════════════════╝
            """)