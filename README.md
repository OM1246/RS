# Course Recommendation System

An AI-powered, full-stack course recommendation engine built using **Knowledge-Based and Constraint-Based recommendation techniques**. Features a premium, glassmorphism UI.

## 🌟 Core Features
- **Constraint-Based Filtering**: Eliminates options strictly based on hard requirements (e.g., budget constraints, extreme skill mismatch).
- **Weighted Scoring Logic**: Ranks valid courses using a multi-factor formula:
  `Score = (Interest*0.4) + (Level*0.3) + (Goal*0.2) + (Budget*0.1) + Rating Bonus`
- **Modern UI/UX**: Premium styling built purely with Vanilla CSS and JS without heavy frameworks.

## 🔧 Prerequisites
- Python 3.8+ installed on your system.

## 🚀 Setup & Run Instructions (Windows / Mac / Linux)

### Step 1: Open Terminal in the Project Directory
Ensure you are in the directory containing `app.py`.

### Step 2: Create a Virtual Environment (Recommended)
This keeps dependencies isolated.
**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```
**On Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python app.py
```

### Step 5: View in Browser
Open your web browser and navigate to:
**http://127.0.0.1:5000**

You will be greeted by the recommendation dashboard. Fill in your profile details and click "Get Recommendations" to test the constraint logic and scoring algorithm!
