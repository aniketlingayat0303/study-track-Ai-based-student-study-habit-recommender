import pandas as pd
import numpy as np
import os

def generate_synthetic_data(num_samples=1000):
    np.random.seed(42)
    
    student_ids = [f"STU{i:04d}" for i in range(1, num_samples + 1)]
    genders = np.random.choice(["Male", "Female", "Other"], size=num_samples, p=[0.48, 0.48, 0.04])
    ages = np.random.randint(18, 25, size=num_samples)
    departments = np.random.choice(["Computer Science", "Engineering", "Business", "Arts", "Science"], size=num_samples)
    
    # Generate base profiles (clusters) explicitly for realism
    # 0: Focused, 1: Balanced, 2: Distracted, 3: Overstressed
    cluster_labels = np.random.choice([0, 1, 2, 3], size=num_samples, p=[0.3, 0.4, 0.15, 0.15])
    
    attendance = np.zeros(num_samples)
    study_hours = np.zeros(num_samples)
    stress_level = np.zeros(num_samples) # 1-10
    sleep_hours = np.zeros(num_samples)
    
    for i, label in enumerate(cluster_labels):
        if label == 0: # Focused learners
            attendance[i] = np.random.randint(90, 101)
            study_hours[i] = np.random.uniform(20, 40)
            stress_level[i] = np.random.randint(2, 6)
            sleep_hours[i] = np.random.uniform(7, 9)
        elif label == 1: # Balanced learners
            attendance[i] = np.random.randint(75, 95)
            study_hours[i] = np.random.uniform(10, 25)
            stress_level[i] = np.random.randint(4, 8)
            sleep_hours[i] = np.random.uniform(6, 8)
        elif label == 2: # Distracted learners
            attendance[i] = np.random.randint(50, 80)
            study_hours[i] = np.random.uniform(2, 12)
            stress_level[i] = np.random.randint(3, 7)
            sleep_hours[i] = np.random.uniform(5, 8)
        else: # Overstressed learners
            attendance[i] = np.random.randint(70, 100)
            study_hours[i] = np.random.uniform(25, 50)
            stress_level[i] = np.random.randint(7, 11)
            sleep_hours[i] = np.random.uniform(3, 6)
            
    # Add noise
    attendance = np.clip(attendance + np.random.normal(0, 5, num_samples), 0, 100)
    
    midterm_score = np.clip(attendance * 0.4 + study_hours * 1.5 - stress_level * 2 + sleep_hours * 2 + np.random.normal(0, 10, num_samples), 0, 100)
    final_score = np.clip(attendance * 0.45 + study_hours * 1.8 - stress_level * 2.5 + sleep_hours * 2.5 + np.random.normal(0, 10, num_samples), 0, 100)
    assignments_avg = np.clip(attendance * 0.5 + study_hours * 1.2 + np.random.normal(0, 5, num_samples), 0, 100)
    quizzes_avg = np.clip((midterm_score + final_score) / 2 + np.random.normal(0, 5, num_samples), 0, 100)
    participation_score = np.clip(attendance * 0.8 + np.random.normal(0, 10, num_samples), 0, 100)
    projects_score = np.clip(study_hours * 2 + attendance * 0.2 + np.random.normal(0, 10, num_samples), 0, 100)
    
    total_score = (midterm_score * 0.25 + final_score * 0.35 + assignments_avg * 0.15 + quizzes_avg * 0.1 + participation_score * 0.05 + projects_score * 0.1)
    
    def assign_grade(score):
        if score >= 90: return "A"
        if score >= 80: return "B"
        if score >= 70: return "C"
        if score >= 60: return "D"
        return "F"
        
    grades = [assign_grade(s) for s in total_score]
    
    extracurricular = np.random.choice(["Yes", "No"], size=num_samples)
    internet_access = np.random.choice(["Yes", "No"], size=num_samples, p=[0.9, 0.1])
    parent_education = np.random.choice(["High School", "Bachelor's", "Master's", "PhD"], size=num_samples)
    family_income = np.random.choice(["Low", "Medium", "High"], size=num_samples)
    
    df = pd.DataFrame({
        "Student_ID": student_ids,
        "Gender": genders,
        "Age": ages,
        "Department": departments,
        "Attendance": attendance.round(2),
        "Midterm_Score": midterm_score.round(2),
        "Final_Score": final_score.round(2),
        "Assignments_Avg": assignments_avg.round(2),
        "Quizzes_Avg": quizzes_avg.round(2),
        "Participation_Score": participation_score.round(2),
        "Projects_Score": projects_score.round(2),
        "Total_Score": total_score.round(2),
        "Grade": grades,
        "Study_Hours_per_Week": study_hours.round(2),
        "Extracurricular_Activities": extracurricular,
        "Internet_Access_at_Home": internet_access,
        "Parent_Education_Level": parent_education,
        "Family_Income_Level": family_income,
        "Stress_Level": stress_level.round(0).astype(int),
        "Sleep_Hours_per_Night": sleep_hours.round(2)
    })
    
    # Introduce some missing values randomly
    mask = np.random.rand(num_samples) < 0.05
    df.loc[mask, 'Attendance'] = np.nan
    mask = np.random.rand(num_samples) < 0.03
    df.loc[mask, 'Study_Hours_per_Week'] = np.nan
    
    os.makedirs('dataset', exist_ok=True)
    df.to_csv('dataset/student_dataset.csv', index=False)
    print("Synthetic dataset created at dataset/student_dataset.csv")

if __name__ == "__main__":
    generate_synthetic_data()
