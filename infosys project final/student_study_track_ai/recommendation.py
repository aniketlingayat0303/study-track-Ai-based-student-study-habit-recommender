# Rules and mappings for cluster recommendations

CLUSTER_NAMES = {
    0: "Focused Achiever",
    1: "Balanced Learner", 
    2: "Struggling Learner"
}

def get_recommendation(cluster_id, subject="General"):
    """Retrieve the recommendation dictionary based on the raw cluster id and subject."""
    
    cluster_name = CLUSTER_NAMES.get(cluster_id, "Unknown Learner")
    
    recommendation = {
        "cluster_name": cluster_name,
        "daily_schedule": "",
        "weekly_plan": "",
        "study_technique": "",
        "actionable_tips": [],
        "adaptive_feedback": "",
        "subject_tip": ""
    }
    
    if cluster_name == "Focused Achiever":
        recommendation['daily_schedule'] = "1. Morning: 2 hours Deep Work\n2. Afternoon: 1 hour Review\n3. Evening: 30m Light Reading"
        recommendation['weekly_plan'] = "Target: 25 hours/week. Monday-Friday deep focused sessions. Weekend for mock tests and leisure."
        recommendation['study_technique'] = "60-minute Deep Work Blocks (60 mins focus, 15 mins break)"
        recommendation['actionable_tips'] = [
            "Attempt advanced practice tests",
            "Try the Feynman technique to teach others",
            "Maintain your excellent consistency"
        ]
        recommendation['adaptive_feedback'] = "You're consistently hitting high scores with solid hours. Focus on maintaining mental health and avoiding burnout."
        
    elif cluster_name == "Balanced Learner":
        recommendation['daily_schedule'] = "1. Morning: 2x 25m Pomodoro\n2. Afternoon: 2x 25m Pomodoro\n3. Evening: Active Recall flashcards"
        recommendation['weekly_plan'] = "Target: 15 hours/week. Daily micro-sessions. Consistency over volume."
        recommendation['study_technique'] = "Pomodoro Technique (25 mins focus, 5 mins break)"
        recommendation['actionable_tips'] = [
            "Use Flashcards (Anki/Quizlet) during short breaks",
            "Set micro-goals for every 25-minute block",
            "Take a long 30-minute break after 4 Pomodoros"
        ]
        recommendation['adaptive_feedback'] = "Good balance, but we can optimize. Try eliminating distractions slightly to boost efficiency and push scores into the 90s."
        
    elif cluster_name == "Struggling Learner":
        recommendation['daily_schedule'] = "1. Morning: 20m Focus Mode\n2. Afternoon: 20m Active Reading\n3. Evening: 15m Summarization"
        recommendation['weekly_plan'] = "Target: 10 hours/week. Step-by-step increases. Focus entirely on habit building."
        recommendation['study_technique'] = "Environment Design & Micro-goals"
        recommendation['actionable_tips'] = [
            "Put phone in another room while studying",
            "Use website blockers (e.g., Cold Turkey, Freedom)",
            "Start with just 15 minutes a day, don't overwhelm yourself"
        ]
        recommendation['adaptive_feedback'] = "You are currently facing challenges. The data shows high distraction is bleeding your time. Start by simply building a small 15m daily habit."

    # Subject Wise Tips
    subject_lower = subject.lower()
    if "math" in subject_lower or "physics" in subject_lower:
        recommendation['subject_tip'] = f"For {subject}, active problem-solving is key. Don't just read notes; spend 80% of your time doing practice problems."
    elif "computer" in subject_lower  or "coding" in subject_lower :
        recommendation['subject_tip'] = f"For {subject}, build projects instead of watching tutorials. Apply every concept immediately."
    elif "history" in subject_lower  or "biology" in subject_lower:
        recommendation['subject_tip'] = f"For {subject}, use spacing and active recall. Flashcards and mind maps are extremely effective here."
    else:
        recommendation['subject_tip'] = f"For {subject}, try teaching the core concepts to a rubber duck or friend to expose any gaps in understanding."

    return recommendation
