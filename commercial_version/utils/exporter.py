"""
Экспорт данных с проверкой лицензии
"""

import csv
import json
import os
from datetime import datetime
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class Exporter:
    def __init__(self, limiter):
        self.limiter = limiter
        
    def save_to_xlsx(self, jobs, filename="jobs.xlsx"):
        """Экспорт в Excel (только в PRO)"""
        if not self.limiter.can_export():
            return False
        
        if not jobs:
            print("No jobs to save")
            return False
        
        try:
            os.makedirs("data", exist_ok=True)
            filepath = os.path.join("data", filename)
            
            # Конвертируем в DataFrame
            df = pd.DataFrame(jobs)
            
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Jobs', index=False)
                
                # Добавляем водяной знак для демо
                if self.limiter.is_demo:
                    workbook = writer.book
                    worksheet = writer.sheets['Jobs']
                    from openpyxl.styles import Font
                    
                    watermark = "DEMO VERSION - Get PRO at your@email.com"
                    cell = worksheet.cell(row=len(jobs)+3, column=1)
                    cell.value = watermark
                    cell.font = Font(color="FF0000", italic=True)
            
            print(f"✓ Saved {len(jobs)} jobs to {filepath}")
            
            # Если демо, показываем сообщение
            if self.limiter.is_demo:
                print("\n⚠️ DEMO VERSION: Only first 10 jobs shown")
                print("💡 Get PRO for unlimited export: your@email.com\n")
            
            return True
            
        except Exception as e:
            logger.error(f"Error saving to XLSX: {e}")
            return False
    
    def save_to_csv(self, jobs, filename="jobs.csv"):
        """Экспорт в CSV"""
        if not jobs:
            return False
        
        try:
            os.makedirs("data", exist_ok=True)
            filepath = os.path.join("data", filename)
            
            with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=jobs[0].keys())
                writer.writeheader()
                writer.writerows(jobs)
            
            print(f"✓ Saved to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
            return False
    
    def save_to_json(self, jobs, filename="jobs.json"):
        """Экспорт в JSON"""
        if not jobs:
            return False
        
        try:
            os.makedirs("data", exist_ok=True)
            filepath = os.path.join("data", filename)
            
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(jobs, f, ensure_ascii=False, indent=2)
            
            print(f"✓ Saved to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error saving to JSON: {e}")
            return False