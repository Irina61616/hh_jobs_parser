import csv
import json
import os
from datetime import datetime
from scraper.hh_scraper import HHScraper
import argparse
import pandas as pd

def save_to_csv(jobs, filename="jobs.csv"):
    """Сохранение в CSV"""
    if not jobs:
        print("No jobs to save")
        return False
    
    try:
        os.makedirs("data", exist_ok=True)
        filepath = os.path.join("data", filename)
        
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=jobs[0].keys())
            writer.writeheader()
            writer.writerows(jobs)
        
        print(f"✓ Saved {len(jobs)} jobs to {filepath}")
        return True
    except Exception as e:
        print(f"✗ Error saving to CSV: {e}")
        return False

def save_to_json(jobs, filename="jobs.json"):
    """Сохранение в JSON"""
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
        print(f"✗ Error saving to JSON: {e}")
        return False

def save_to_xlsx(jobs, filename="jobs.xlsx"):
    """Сохранение в Excel XLSX с форматированием"""
    if not jobs:
        print("No jobs to save")
        return False
    
    try:
        os.makedirs("data", exist_ok=True)
        filepath = os.path.join("data", filename)
        
        df = pd.DataFrame(jobs)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Jobs', index=False)
            
            workbook = writer.book
            worksheet = writer.sheets['Jobs']
            
            for col in worksheet.columns:
                max_length = 0
                col_letter = col[0].column_letter
                
                for cell in col:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[col_letter].width = adjusted_width
            
            worksheet.auto_filter.ref = worksheet.dimensions
            
            from openpyxl.styles import Font, PatternFill, Alignment
            
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            
            for cell in worksheet[1]:
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
            
            worksheet.freeze_panes = 'A2'
            
            create_stats_sheet(df, writer)
        
        print(f"✓ Saved {len(jobs)} jobs to {filepath}")
        return True
    except Exception as e:
        print(f"✗ Error saving to XLSX: {e}")
        print("  Tip: Install openpyxl: pip install openpyxl")
        return False

def create_stats_sheet(df, writer):
    """Создание листа со статистикой"""
    try:
        stats_data = {
            'Показатель': [
                'Всего вакансий',
                'Уникальных компаний',
                'Города',
                'Уровни',
                'Топ-10 навыков'
            ],
            'Значение': [
                len(df),
                df['company'].nunique(),
                ', '.join(df['location'].value_counts().head(5).index.tolist()),
                ', '.join([f"{k}: {v}" for k, v in df['level'].value_counts().items()]),
                ''
            ]
        }
        
        stats_df = pd.DataFrame(stats_data)
        stats_df.to_excel(writer, sheet_name='Statistics', index=False)
        
        skills = df["skills"].dropna().str.split(", ")
        all_skills = skills.explode()
        top_skills = all_skills.value_counts().head(10).reset_index()
        top_skills.columns = ['Навык', 'Количество']
        top_skills.to_excel(writer, sheet_name='Top Skills', index=False)
        
        top_companies = df['company'].value_counts().head(10).reset_index()
        top_companies.columns = ['Компания', 'Количество вакансий']
        top_companies.to_excel(writer, sheet_name='Top Companies', index=False)
        
    except Exception as e:
        print(f"  Warning: Could not create stats sheet: {e}")

def save_to_all_formats(jobs, search_text):
    """Сохранить во все форматы"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    base_filename = f"jobs_{search_text}_{timestamp}"
    
    results = {
        'csv': save_to_csv(jobs, f"{base_filename}.csv"),
        'json': save_to_json(jobs, f"{base_filename}.json"),
        'xlsx': save_to_xlsx(jobs, f"{base_filename}.xlsx")
    }
    
    return results

def main():
    parser = argparse.ArgumentParser(description="HH.ru job scraper")
    parser.add_argument("--search", default="python", help="Search query")
    parser.add_argument("--pages", type=int, default=5, help="Number of pages to parse")
    parser.add_argument("--format", default="xlsx", 
                       choices=["csv", "json", "xlsx", "all"], 
                       help="Output format")
    
    args = parser.parse_args()
    
    print(f"🔍 Searching for '{args.search}' jobs...")
    print(f"📄 Parsing {args.pages} pages...")
    
    scraper = HHScraper()
    jobs = scraper.scrape(search_text=args.search, pages=args.pages)
    
    if not jobs:
        print("❌ No jobs found!")
        return
    
    print(f"✅ Found {len(jobs)} jobs")
    
    if args.format == "all":
        save_to_all_formats(jobs, args.search)
    elif args.format == "csv":
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        save_to_csv(jobs, f"jobs_{args.search}_{timestamp}.csv")
    elif args.format == "json":
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        save_to_json(jobs, f"jobs_{args.search}_{timestamp}.json")
    elif args.format == "xlsx":
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        save_to_xlsx(jobs, f"jobs_{args.search}_{timestamp}.xlsx")

if __name__ == "__main__":
    main()