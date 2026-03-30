import requests
from bs4 import BeautifulSoup
from scraper.utils import extract_skills, detect_level
import time
from fake_useragent import UserAgent

class HHScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        
    def get_headers(self):
        return {
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
        }
    
    def get_page(self, url, params=None):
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
            print(f"Error fetching page: {e}")
            return None
    
    def parse_jobs(self, html):
        soup = BeautifulSoup(html, "html.parser")
        # Более надежные селекторы
        job_elements = soup.find_all("div", {"data-qa": "vacancy-serp__vacancy"})
        
        if not job_elements:
            # Fallback для старых селекторов
            job_elements = soup.find_all("div", class_="vacancy-serp-item")
        
        jobs = []
        for elem in job_elements:
            # Заголовок
            title_elem = elem.find("a", {"data-qa": "serp-item__title"})
            if not title_elem:
                title_elem = elem.find("a", class_="bloko-link")
            
            # Компания
            company_elem = elem.find("a", {"data-qa": "vacancy-serp__vacancy-employer"})
            if not company_elem:
                company_elem = elem.find("div", class_="vacancy-serp-item__meta-info")
            
            # Локация
            location_elem = elem.find("div", {"data-qa": "vacancy-serp__vacancy-address"})
            if not location_elem:
                location_elem = elem.find("div", class_="vacancy-serp-item__meta-info", 
                                        text=lambda x: x and ("г." in x or "город" in x))
            
            # Зарплата
            salary_elem = elem.find("span", {"data-qa": "vacancy-serp__vacancy-compensation"})
            salary = salary_elem.text.strip() if salary_elem else "Не указана"
            
            if title_elem and company_elem:
                title = title_elem.text.strip()
                company = company_elem.text.strip()
                location = location_elem.text.strip() if location_elem else "Не указано"
                
                skills = extract_skills(title + " " + company)
                level = detect_level(title)
                
                jobs.append({
                    "title": title,
                    "company": company,
                    "location": location,
                    "salary": salary,
                    "skills": ", ".join(skills),
                    "level": level
                })
        
        return jobs
    
    def scrape(self, search_text="python", pages=5):
        """Парсинг с пагинацией"""
        all_jobs = []
        base_url = "https://hh.ru/search/vacancy"
        
        for page in range(pages):
            print(f"Parsing page {page + 1}...")
            
            params = {
                "text": search_text,
                "area": 1,  # Москва, можно изменить
                "page": page
            }
            
            html = self.get_page(base_url, params)
            if html:
                jobs = self.parse_jobs(html)
                all_jobs.extend(jobs)
                time.sleep(1)  # Задержка чтобы не заблокировали
            else:
                break
        
        return all_jobs
