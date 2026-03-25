def get_recommendation(cluster_id):
    """
    Returns study habit recommendations based on the cluster ID.
    Note: The mapping of cluster_id to behavior might vary depending on KMeans initialization.
    For demonstration, we use a fixed mapping.
    """
    recommendations = {
        0: {
            "Profile": "Focused Learner",
            "Recommended Study Hours": "20-30 hours/week",
            "Break Pattern": "Long focused study sessions (90 minutes) followed by 15-20 min breaks.",
            "Study Technique": "Deep Work - eliminate all distractions during the 90-minute blocks.",
            "Sleep Suggestion": "Maintain 7-8 hours of sleep. Your current sleep schedule seems optimal.",
            "Color": "green"
        },
        1: {
            "Profile": "Balanced Learner",
            "Recommended Study Hours": "15-20 hours/week",
            "Break Pattern": "Balanced schedule with daily revision. 50 minutes study, 10 minutes break.",
            "Study Technique": "Active Recall and Spaced Repetition to maintain retention with moderate hours.",
            "Sleep Suggestion": "Ensure you get 7-9 hours. Consistency is key for balanced learning.",
            "Color": "blue"
        },
        2: {
            "Profile": "Distracted Learner",
            "Recommended Study Hours": "Increase to 10-15 hours incrementally.",
            "Break Pattern": "Pomodoro technique (25 min study + 5 min break) to build focus.",
            "Study Technique": "Remove phones and social media. Focus on small, manageable tasks.",
            "Sleep Suggestion": "Try to fix your sleep schedule. Aim for 8 hours strictly to improve focus.",
            "Color": "orange"
        },
        3: {
            "Profile": "Overstressed Learner",
            "Recommended Study Hours": "Reduce to 25-30 hours. Quality over quantity.",
            "Break Pattern": "Short sessions (45 mins) + stress reduction activities (meditation, walking) during breaks.",
            "Study Technique": "Feynman Technique - ensure deep understanding rather than rote memorization to reduce anxiety.",
            "Sleep Suggestion": "Prioritize sleep! You need at least 7-8 hours to allow your brain to recover from stress.",
            "Color": "red"
        }
    }
    
    # Fallback if cluster_id is out of bounds
    return recommendations.get(int(cluster_id), recommendations[1])
