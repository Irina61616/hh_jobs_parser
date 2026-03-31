"""
Веб-интерфейс для HH.ru Job Scraper PRO
"""

import sys
import os
import json
import threading
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

from license.license_manager import LicenseManager
from license.demo_limiter import DemoLimiter
from core.scraper import HHScraperPro
from utils.exporter import Exporter

app = Flask(__name__)
CORS(app)

scraping_status = {
    'is_running': False,
    'progress': 0,
    'total': 0,
    'current_page': 0,
    'jobs_found': 0,
    'status': 'idle',
    'is_demo': True
}

current_jobs = []
license_manager = None
demo_limiter = None

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    """Получить статус парсинга"""
    global scraping_status
    return jsonify(scraping_status)

@app.route('/api/search', methods=['POST'])
def start_search():
    """Запустить поиск"""
    global scraping_status, current_jobs, license_manager, demo_limiter
    
    if scraping_status['is_running']:
        return jsonify({'error': 'Scraping already in progress'}), 400
    
    data = request.json
    search_query = data.get('search', 'python')
    pages = int(data.get('pages', 5))
    
    license_manager = LicenseManager()
    license_manager.check_license()
    demo_limiter = DemoLimiter(license_manager)
    
    scraping_status['is_demo'] = demo_limiter.is_demo
    
    if demo_limiter.is_demo and pages > demo_limiter.max_pages:
        pages = demo_limiter.max_pages
    
    thread = threading.Thread(target=run_scraper, args=(search_query, pages))
    thread.daemon = True
    thread.start()
    
    return jsonify({'status': 'started'})

@app.route('/api/export', methods=['POST'])
def export_data():
    """Экспорт данных"""
    global current_jobs, demo_limiter
    
    if not current_jobs:
        return jsonify({'error': 'No data to export'}), 400
    
    if demo_limiter and demo_limiter.is_demo:
        return jsonify({'error': 'Export disabled in demo mode'}), 403
    
    data = request.json
    format_type = data.get('format', 'xlsx')
    
    exporter = Exporter(demo_limiter)
    
    try:
        if format_type == 'xlsx':
            filename = f"jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            filepath = os.path.join('data', filename)
            os.makedirs('data', exist_ok=True)
            
            if exporter.save_to_xlsx(current_jobs, filepath):
                return send_file(filepath, as_attachment=True, download_name=filename)
                
        elif format_type == 'csv':
            filename = f"jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = os.path.join('data', filename)
            os.makedirs('data', exist_ok=True)
            
            if exporter.save_to_csv(current_jobs, filepath):
                return send_file(filepath, as_attachment=True, download_name=filename)
                
        elif format_type == 'json':
            filename = f"jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join('data', filename)
            os.makedirs('data', exist_ok=True)
            
            if exporter.save_to_json(current_jobs, filepath):
                return send_file(filepath, as_attachment=True, download_name=filename)
        
        return jsonify({'error': 'Export failed'}), 500
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def run_scraper(search_query, pages):
    """Запуск парсера"""
    global scraping_status, current_jobs, license_manager, demo_limiter
    
    scraping_status = {
        'is_running': True,
        'progress': 0,
        'total': pages,
        'current_page': 0,
        'jobs_found': 0,
        'status': f'Starting search for "{search_query}"...',
        'is_demo': demo_limiter.is_demo
    }
    
    try:
        scraper = HHScraperPro(license_manager, demo_limiter)
        
        current_jobs = scraper.scrape(search_text=search_query, pages=pages)
        
        scraping_status['jobs_found'] = len(current_jobs)
        scraping_status['status'] = f'Completed! Found {len(current_jobs)} jobs'
        
        if demo_limiter.is_demo and len(current_jobs) >= demo_limiter.max_jobs:
            scraping_status['status'] += ' (Demo limit reached)'
        
    except Exception as e:
        scraping_status['status'] = f'Error: {str(e)}'
        print(f"Scraping error: {e}")
    
    finally:
        scraping_status['is_running'] = False
        scraping_status['progress'] = scraping_status['total']

def run_web_interface(port=5000):
    """Запуск веб-интерфейса"""
    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)