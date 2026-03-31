import json
import os
import random
import kagglehub
import pandas as pd

COURSES_FILE = 'data/courses.json'

def generate_rating(reviews):
    # Give a rating between 4.0 and 5.0 based on review count
    base = 4.0
    if reviews > 10000:
        base = 4.8
    elif reviews > 5000:
        base = 4.6
    elif reviews > 1000:
        base = 4.5
    elif reviews > 100:
        base = 4.2
    
    # Add small randomness
    return round(base + random.uniform(0.0, 0.2), 1)

def extract_duration(duration_str):
    try:
        if 'hours' in duration_str:
            return float(duration_str.replace(' hours', '').replace(' hour', ''))
        elif 'mins' in duration_str:
            return float(duration_str.replace(' mins', '')) / 60.0
    except:
        return 1.0
    return 1.0

def augment_dataset():
    # Load original
    if os.path.exists(COURSES_FILE):
        with open(COURSES_FILE, 'r', encoding='utf-8') as f:
            original_courses = json.load(f)
    else:
        original_courses = []

    existing_titles = set(c.get('title', '').lower() for c in original_courses)

    # Load Kaggle
    print("Downloading Kaggle dataset...")
    path = kagglehub.dataset_download("shailx/course-recommendation-system-dataset")
    csv_file = None
    for file in os.listdir(path):
        if file.endswith('.csv'):
            csv_file = os.path.join(path, file)
            break

    if not csv_file:
        print("CSV file not found.")
        return

    print(f"Loading {csv_file}")
    df = pd.read_csv(csv_file)

    new_courses = []
    
    # Kaggle subjects generally orbit around Business, Design, Web Development, Music
    for _, row in df.iterrows():
        title = str(row.get('course_title', ''))
        if title.lower() in existing_titles:
            continue
            
        level_map = {
            'All Levels': 'Beginner', 
            'Beginner Level': 'Beginner', 
            'Intermediate Level': 'Intermediate', 
            'Expert Level': 'Advanced'
        }
        level = level_map.get(str(row.get('level')), 'Beginner')
        
        domain = str(row.get('subject', 'General'))
        
        is_paid = row.get('is_paid', True)
        price_type = "Paid" if is_paid else "Free"
        
        duration = extract_duration(str(row.get('content_duration', '')))
        
        reviews = row.get('num_reviews', 0)
        rating = generate_rating(reviews)
        
        # Simple extraction of skills from title
        skills = [word for word in title.split() if len(word) > 4][:3]
        
        goal_tags = ["Skill Improvement"]
        if domain in ["Web Development", "Business Finance"]:
            goal_tags.append("Job")
        
        new_course = {
            "course_id": f"k_{row.get('course_id', random.randint(10000, 99999))}",
            "title": title,
            "domain": domain,
            "level": level,
            "duration_hours": round(duration, 1),
            "price_type": price_type,
            "rating": rating,
            "skills": skills,
            "platform": "Udemy",
            "link": str(row.get('url', '')),
            "goal_tags": goal_tags
        }
        new_courses.append(new_course)

    all_courses = original_courses + new_courses
    
    with open(COURSES_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_courses, f, indent=2)
        
    print(f"Augmented dataset successfully. Total courses: {len(all_courses)}")

if __name__ == "__main__":
    augment_dataset()
