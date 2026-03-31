"""
Вспомогательные функции
"""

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
    
    return list(set(found))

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

def format_size(size_bytes):
    """Форматирование размера файла"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"