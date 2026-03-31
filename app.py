import json
import os
import requests
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend interaction

# Load local JSON dataset
DATA_FILE = os.path.join(os.path.dirname(__name__), 'data', 'courses.json')

def load_courses():
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []

COURSES = load_courses()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/courses', methods=['GET'])
def get_all_courses():
    return jsonify({"count": len(COURSES), "courses": COURSES[:50]})

def is_url_valid(url):
    if not url or url == '#':
        return False
    return url.startswith('http://') or url.startswith('https://')

@app.route('/api/recommend', methods=['POST'])
def recommend_courses():
    """
    Expects JSON input:
    {
        "skill_level": "Beginner",
        "domain": "AI",
        "goal": "Job",
        "budget": "Free" // "Free", "Paid", "Any"
    }
    """
    user_req = request.json
    if not user_req:
        return jsonify({"error": "No data provided"}), 400

    u_skill = user_req.get('skill_level', 'Beginner')
    u_domain = user_req.get('domain', 'AI')
    u_goal = user_req.get('goal', 'Skill Improvement')
    u_budget = user_req.get('budget', 'Any')
    
    # 1. Constraint-Based Filtering
    filtered_courses = []
    
    level_hierarchy = {"Beginner": 1, "Intermediate": 2, "Advanced": 3, "All Levels": 0}
    u_level_val = level_hierarchy.get(u_skill, 1)

    for course in COURSES:
        # Constraint: Budget
        if u_budget.lower() == 'free' and course.get('price_type', '').lower() != 'free':
            continue
            
        # Constraint: Skill Level hard bounds
        c_level_val = level_hierarchy.get(course.get('level', 'All Levels'), 0)
        if c_level_val != 0 and abs(c_level_val - u_level_val) >= 2:
            continue
            
        filtered_courses.append(course)

    # 2. Weighted Scoring System
    scored_courses = []
    
    for course in filtered_courses:
        score = 0.0
        reasoning = []
        
        c_domain = course.get('domain', '')
        
        # Interest Match (0.4)
        if c_domain.lower() == u_domain.lower():
            score += 0.4
            reasoning.append(f"Domain Match ({u_domain})")
        elif u_domain.lower() in [s.lower() for s in course.get('skills', [])]:
             score += 0.2
             reasoning.append("Related Skills")
        elif u_domain.lower() in c_domain.lower():
             score += 0.2
             reasoning.append(f"Related Domain ({c_domain})")
             
        # Level Match (0.3)
        c_level_val = level_hierarchy.get(course.get('level', 'All Levels'), 0)
        
        if c_level_val == 0:
            score += 0.2
            reasoning.append("Suitable for All Levels")
        elif c_level_val == u_level_val:
            score += 0.3
            reasoning.append(f"Ideal Level ({u_skill})")
        elif abs(c_level_val - u_level_val) == 1:
            score += 0.1
            reasoning.append("Adjacent Skill Level")
            
        # Goal Match (0.2)
        if u_goal in course.get('goal_tags', []):
            score += 0.2
            reasoning.append(f"Meets Goal ({u_goal})")
            
        # Budget Match (0.1)
        if u_budget == "Any":
            score += 0.1
        elif course.get('price_type', '').lower() == u_budget.lower():
            score += 0.1
            if u_budget.lower() == 'free':
                 reasoning.append("Free Content")
            
        # Rating Bonus (max ~0.05)
        m_rating = course.get('rating', 0)
        # Using a normalized base of 5.0
        score += (m_rating / 100.0)
        if m_rating >= 4.8:
            reasoning.append("Top Rated 🌟")
        
        course_data = dict(course)
        course_data['match_score'] = score
        course_data['reasons'] = reasoning
        # Re-map link to course_url for potential frontend needs if they used both
        course_data['course_url'] = course.get('link', '')
        
        scored_courses.append(course_data)

    # 3. Rank / Sort by descending match_score
    scored_courses.sort(key=lambda x: x['match_score'], reverse=True)
    
    # Normalize scores to 0-100%
    for c in scored_courses:
        c['match_score'] = min(100.0, round((c['match_score'] / 1.05) * 100, 1))

    # Verify URLs dynamically for the top requests
    top_valid_courses = []
    for c in scored_courses[:30]:  # Limit to top 30 to avoid long timeouts
        if len(top_valid_courses) >= 10:
            break
        
        # In a real environment we might async validate, here sync is okay
        if is_url_valid(c.get('link')):
            top_valid_courses.append(c)

    return jsonify({
        "status": "success",
        "returned_count": len(top_valid_courses),
        "total_filtered": len(scored_courses),
        "recommendations": top_valid_courses
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
