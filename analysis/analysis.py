import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

def analyze(filepath="data/jobs.csv"):
    """Анализ собранных данных"""
    try:
        df = pd.read_csv(filepath)
    except FileNotFoundError:
        print(f"File {filepath} not found")
        return
    
    print(f"Loaded {len(df)} jobs")
    print("\n=== Basic Statistics ===")
    print(f"Unique companies: {df['company'].nunique()}")
    print(f"Cities: {df['location'].value_counts().head(5)}")
    
    # Анализ навыков
    print("\n=== Top Skills ===")
    skills = df["skills"].dropna().str.split(", ")
    all_skills = skills.explode()
    top_skills = all_skills.value_counts().head(10)
    print(top_skills)
    
    # Визуализация
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Top skills
    top_skills.plot(kind="bar", ax=axes[0, 0])
    axes[0, 0].set_title("Top 10 Skills")
    axes[0, 0].set_xlabel("Skills")
    axes[0, 0].set_ylabel("Count")
    plt.setp(axes[0, 0].xaxis.get_majorticklabels(), rotation=45)
    
    # Уровни
    df["level"].value_counts().plot(kind="pie", ax=axes[0, 1], autopct="%1.1f%%")
    axes[0, 1].set_title("Job Levels Distribution")
    
    # Top companies
    df["company"].value_counts().head(10).plot(kind="barh", ax=axes[1, 0])
    axes[1, 0].set_title("Top 10 Companies")
    
    plt.tight_layout()
    plt.savefig("analysis_results.png", dpi=100, bbox_inches="tight")
    plt.show()
    
    # Экспорт отчета
    report = {
        "total_jobs": len(df),
        "unique_companies": df["company"].nunique(),
        "top_skills": top_skills.to_dict(),
        "level_distribution": df["level"].value_counts().to_dict()
    }
    
    import json
    with open("analysis_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print("\nReports saved: analysis_results.png, analysis_report.json")

if __name__ == "__main__":
    analyze()