import re

TECH_KEYWORDS = [
    "Python", "JavaScript", "React", "Node.js", "TypeScript",
    "C++", "Java", "SQL", "Django", "Flask", "FastAPI",
    "Docker", "Kubernetes", "AWS", "Git", "PostgreSQL",
    "MongoDB", "Redis", "REST API", "GraphQL"
]

def extract_skills(text):
    """Извлечение навыков из текста"""
    found = []
    text_lower = text.lower()
    
    for tech in TECH_KEYWORDS:
        if tech.lower() in text_lower:
            found.append(tech)
    
    return list(set(found))  # Убираем дубликаты

def detect_level(title):
    """Определение уровня вакансии"""
    title_lower = title.lower()
    
    if any(word in title_lower for word in ["junior", "стажер", "intern", "trainee"]):
        return "Junior"
    elif any(word in title_lower for word in ["senior", "lead", "team lead", "principal"]):
        return "Senior"
    elif any(word in title_lower for word in ["middle", "mid-level"]):
        return "Middle"
    else:
        return "Не указан"

def parse_salary(salary_text):
    """Парсинг зарплаты из текста"""
    if not salary_text or salary_text == "Не указана":
        return None, None, None
    
    # Регулярка для извлечения чисел
    numbers = re.findall(r'(\d[\d\s]*)', salary_text)
    numbers = [int(n.replace('\xa0', '').replace(' ', '')) for n in numbers]
    
    if len(numbers) == 1:
        return numbers[0], None, None
    elif len(numbers) == 2:
        return numbers[0], numbers[1], None
    
    return None, None, None