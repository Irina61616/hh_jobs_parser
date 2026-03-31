"""
Основной парсер с поддержкой лицензий
"""

import requests
from bs4 import BeautifulSoup
import time
import logging
from fake_useragent import UserAgent
from typing import List, Dict, Optional
from license.demo_limiter import DemoLimiter

logger = logging.getLogger(__name__)

class HHScraperPro:
    def __init__(self, license_manager, demo_limiter):
        self.license = license_manager
        self.limiter = demo_limiter
        self.ua = UserAgent()
        self.session = requests.Session()
        self.results = []
        
    def get_headers(self):
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
        }
    
    def get_page(self, url: str, params: Optional[Dict] = None) -> Optional[str]:
        """Получить страницу с retry"""
        max_retries = 3 if not self.limiter.is_demo else 1
        
        for attempt in range(max_retries):
            try:
                response = self.session.get(
                    url,
                    headers=self.get_headers(),
                    params=params,
                    timeout=10
                )
                response.raise_for_status()
                return response.text
            except requests.RequestException as e:
                logger.error(f"Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Failed to fetch {url}")
                    return None
        return None
    
    def parse_job(self, elem) -> Optional[Dict]:
        """Парсинг одной вакансии"""
        try:
            title_elem = elem.find("a", {"data-qa": "serp-item__title"})
            if not title_elem:
                return None
            
            title = title_elem.text.strip()
            
            if not self.limiter.can_add_job():
                return None
            
            company_elem = elem.find("a", {"data-qa": "vacancy-serp__vacancy-employer"})
            company = company_elem.text.strip() if company_elem else "Не указано"
            
            location_elem = elem.find("div", {"data-qa": "vacancy-serp__vacancy-address"})
            location = location_elem.text.strip() if location_elem else "Не указано"
            
            salary_elem = elem.find("span", {"data-qa": "vacancy-serp__vacancy-compensation"})
            salary = salary_elem.text.strip() if salary_elem else "Не указана"
            
            from utils.helpers import extract_skills, detect_level
            skills = extract_skills(title + " " + company)
            level = detect_level(title)
            
            return {
                "title": title,
                "company": company,
                "location": location,
                "salary": salary,
                "skills": ", ".join(skills),
                "level": level,
                "url": title_elem.get('href', '')
            }
            
        except Exception as e:
            logger.error(f"Error parsing job: {e}")
            return None
    
    def scrape(self, search_text: str = "python", pages: int = 5) -> List[Dict]:
        """Основной метод парсинга"""
        all_jobs = []
        base_url = "https://hh.ru/search/vacancy"
        
        max_pages = min(pages, self.limiter.max_pages) if self.limiter.is_demo else pages
        
        for page in range(max_pages):
            logger.info(f"Parsing page {page + 1}/{max_pages}")
            
            params = {
                "text": search_text,
                "area": 1,
                "page": page
            }
            
            html = self.get_page(base_url, params)
            if not html:
                continue
            
            soup = BeautifulSoup(html, "html.parser")
            job_elements = soup.find_all("div", {"data-qa": "vacancy-serp__vacancy"})
            
            for elem in job_elements:
                job = self.parse_job(elem)
                if job:
                    all_jobs.append(job)
                    
                    if self.limiter.is_demo and len(all_jobs) >= self.limiter.max_jobs:
                        logger.info(f"Demo limit reached: {self.limiter.max_jobs} jobs")
                        break
            
            time.sleep(1)
            
            if self.limiter.is_demo and len(all_jobs) >= self.limiter.max_jobs:
                break
        
        self.results = all_jobs
        return all_jobs
    
    def get_stats(self) -> Dict:
        """Получить статистику по результатам"""
        if not self.results:
            return {}
        
        stats = {
            'total_jobs': len(self.results),
            'unique_companies': len(set(job['company'] for job in self.results)),
            'levels': {},
            'top_skills': {}
        }
        
        for job in self.results:
            level = job['level']
            stats['levels'][level] = stats['levels'].get(level, 0) + 1
        
        all_skills = []
        for job in self.results:
            skills = job['skills'].split(', ')
            all_skills.extend(skills)
        
        from collections import Counter
        top_skills = Counter(all_skills).most_common(10)
        stats['top_skills'] = dict(top_skills)
        
        return stats