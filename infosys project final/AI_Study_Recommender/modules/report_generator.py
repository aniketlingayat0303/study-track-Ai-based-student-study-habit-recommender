import datetime

def generate_text_report(student_name, profile, input_metrics, recommendations, predicted_score=None):
    """
    Generates a formatted text report for the student.
    """
    report = f"""
==================================================
AI STUDY HABIT RECOMMENDER - PERSONALIZED REPORT
==================================================
Date: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Student: {student_name}
Learner Archetype: {profile}
--------------------------------------------------

YOUR CURRENT METRICS:
- Study Hours: {input_metrics.get('Study_Hours_per_Week', 'N/A')} hrs/week
- Stress Level: {input_metrics.get('Stress_Level', 'N/A')}/10
- Sleep Hours: {input_metrics.get('Sleep_Hours_per_Night', 'N/A')} hrs/night
- Attendance: {input_metrics.get('Attendance', 'N/A')}%
- Current Score: {input_metrics.get('Total_Score', 'N/A')}%

--------------------------------------------------
YOUR PERSONALIZED RECOMMENDATIONS:

[⏱️] Recommended Study Hours:
{recommendations.get('Recommended Study Hours', 'N/A')}

[☕] Break Pattern:
{recommendations.get('Break Pattern', 'N/A')}

[🧠] Study Technique:
{recommendations.get('Study Technique', 'N/A')}

[🛏️] Sleep Suggestion:
{recommendations.get('Sleep Suggestion', 'N/A')}

--------------------------------------------------
{f'PREDICTED PERFORMANCE (AI ENGINE):' if predicted_score else ''}
{f'Based on your habits, your predicted score is: {predicted_score:.1f}%' if predicted_score else ''}

==================================================
Keep pushing forward! Consistency is the key to success.
==================================================
"""
    return report

def generate_report_filename(student_name):
    return f"{student_name}_Study_Report_{datetime.datetime.now().strftime('%Y%m%d')}.txt"
