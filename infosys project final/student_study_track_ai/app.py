import os
import sqlite3
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from model import predict_cluster_and_score, train_model, CSV_PATH, load_data
from recommendation import get_recommendation
import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_key_student_study_track'
DB_PATH = os.path.join(os.path.dirname(__file__), 'database.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Create Users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE,
            email TEXT UNIQUE,
            password TEXT,
            role TEXT DEFAULT 'student',
            streak INTEGER DEFAULT 0,
            last_login TEXT
        )
    ''')
    # Create Logs table
    c.execute('''
        CREATE TABLE IF NOT EXISTS study_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            study_hours REAL,
            quiz_score REAL,
            distraction_level INTEGER,
            session_duration INTEGER,
            night_preference TEXT,
            subject TEXT,
            date TEXT
        )
    ''')
    
    # Create default admin if not exists
    c.execute("SELECT * FROM users WHERE student_id='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (student_id, email, password, role) VALUES (?, ?, ?, ?)",
                  ('admin', 'admin@system.com', generate_password_hash('Admin123!'), 'admin'))
    
    conn.commit()
    conn.close()

init_db()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ----- AUTH ROUTES -----
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        student_id = request.form['student_id']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        role = request.form.get('role', 'student')
        
        if password != confirm_password:
            flash("Passwords do not match!", "danger")
            return redirect(url_for('signup'))
            
        hashed_password = generate_password_hash(password)
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO users (student_id, email, password, role) VALUES (?, ?, ?, ?)",
                         (student_id, email, hashed_password, role))
            conn.commit()
            flash("Signup successful! Please login.", "success")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Student ID or Email already exists.", "danger")
            return redirect(url_for('signup'))
        finally:
            conn.close()
            
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email      = request.form['email']
        password   = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        
        if user and check_password_hash(user['password'], password):
            session['user_id']   = user['id']
            session['student_id'] = user['student_id']
            session['role']      = user['role']
            session['streak']    = user['streak']
            
            # Update streak
            today = datetime.datetime.now().strftime("%Y-%m-%d")
            last_login = user['last_login']
            new_streak = user['streak']
            if last_login != today:
                new_streak += 1
                conn.execute("UPDATE users SET streak = ?, last_login = ? WHERE id = ?",
                             (new_streak, today, user['id']))
                conn.commit()
                session['streak'] = new_streak
            conn.close()
            
            # Redirect based on role
            if user['role'] == 'admin':
                flash(f"Welcome back, Admin! You are now in the control center.", "success")
                return redirect(url_for('admin'))
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password.", "danger")
            conn.close()
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

def simulate_ai_chat(message):
    message = message.lower()
    if 'focus' in message or 'distract' in message:
        return "I recommend using the Pomodoro technique (25 mins study, 5 mins rest)! Also, completely silencing notifications can dramatically decrease your 'Distraction Level' based on our KMeans clustering."
    elif 'score' in message or 'grade' in message or 'exam' in message:
        return "Our Linear Regression predictor shows that your score heavily relies on 'Study Hours' and avoiding distractions! Try adding 30 minutes of high-focus study time today to immediately boost your projected score."
    elif 'sleep' in message or 'night' in message or 'tired' in message:
        return "Studying late at night works for some 'Night Owls', but getting 7-8 hours of sleep is proven to solidify memory retention. Try to balance your schedule!"
    elif 'math' in message or 'physics' in message:
        return "For quantitative subjects, active recall is absolutely essential! Don't just read the textbook—solve practice problems without looking at the solutions."
    else:
        return "That's a great question! As your AI Study Tutor, I'd suggest looking at your 'Assess Me' tab to get a personalized statistical blueprint. Stay focused and keep up the great work!"

@app.route('/chat')
def chat():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def api_chat():
    if 'user_id' not in session: return jsonify({"error": "Unauthorized"}), 401
    user_msg = request.json.get('message', '')
    ai_response = simulate_ai_chat(user_msg)
    return jsonify({"response": ai_response})


# ----- MAIN APP ROUTES -----
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    df = load_data()
    total_students = len(df['student_id'].unique()) if 'student_id' in df.columns else len(df)
    
    # Dynamically extract all numerical KPIs
    num_cols = df.select_dtypes(include=['float64', 'int64']).columns
    kpi_data = {}
    for col in num_cols:
        if col not in ['id', 'student_id', 'cluster', 'night_encoded']:
            kpi_data[str(col).replace('_', ' ').title()] = round(float(df[col].mean()), 1)
            
    # Cluster distribution
    cluster_dist = "Not Clustered"
    students_per_cluster = {}
    if 'cluster' in df.columns:
        c_names = {0: "Focused", 1: "Balanced", 2: "Struggling"}
        mode_cluster = df['cluster'].mode()[0]
        cluster_dist = c_names.get(mode_cluster, "Unknown Profile")
        
        counts = df['cluster'].value_counts()
        for k, v in counts.items():
            students_per_cluster[c_names.get(k, str(k))] = int(v)
            
    # Top Students
    if 'quiz_score' in df.columns:
        top_students = df.nlargest(5, 'quiz_score')[['student_id', 'subject', 'quiz_score']].head(5).to_dict('records')
    else:
        top_students = []
        
    # Advanced Correlation Heatmap Data
    corr_matrix = df[num_cols].corr().round(2).fillna(0)
    heatmap_data = corr_matrix.to_dict('index')
    heatmap_cols = [str(c).replace('_', ' ').title() for c in corr_matrix.columns if c not in ['cluster', 'id', 'night_encoded']]
    
    filtered_heatmap = {}
    for row_name, row_vals in heatmap_data.items():
        if row_name not in ['cluster', 'id', 'night_encoded']:
            filtered_heatmap[str(row_name).replace('_', ' ').title()] = {str(k).replace('_', ' ').title(): float(v) for k, v in row_vals.items() if k not in ['cluster', 'id', 'night_encoded']}

    # Trend features for JS dropdown
    trend_features = [str(c) for c in num_cols if c not in ['cluster', 'id', 'night_encoded']]
            
    return render_template('dashboard.html', 
                           total_students=total_students, 
                           kpi_data=kpi_data,
                           cluster_dist=cluster_dist,
                           students_per_cluster=students_per_cluster,
                           top_students=top_students,
                           heatmap=filtered_heatmap,
                           heatmap_cols=heatmap_cols,
                           trend_features=trend_features)

@app.route('/api/dashboard_data')
def dashboard_data():
    if 'user_id' not in session: return jsonify({"error": "Unauthorized"}), 401
    try:
        df = load_data()
        c_names = {0: "Focused", 1: "Balanced", 2: "Struggling"}
        
        # --- Helper for safe float JSON conversion ---
        def safe_float(val):
            try:
                f = float(val)
                return 0.0 if pd.isna(f) else f
            except:
                return 0.0

        # --- Cluster Distribution (pie/donut chart) ---
        pie_labels, pie_data = [], []
        if 'cluster' in df.columns:
            df_c = df.dropna(subset=['cluster']).copy()
            if not df_c.empty:
                df_c['cluster'] = df_c['cluster'].astype(int)
                counts = df_c['cluster'].value_counts().sort_index()
                pie_labels = [c_names.get(k, str(k)) for k in counts.index.tolist()]
                pie_data   = [int(v) for v in counts.tolist()]

        # --- Dynamic Trend Line ---
        feature = request.args.get('feature', 'study_hours')
        num_cols = df.select_dtypes(include='number').columns.tolist()
        safe_cols = [c for c in num_cols if c not in ['cluster', 'id', 'night_encoded']]
        if feature not in df.columns and safe_cols:
            feature = safe_cols[0]
            
        line_labels, line_data = [], []
        if 'date' in df.columns and feature in df.columns:
            trend_df = df.groupby('date')[feature].mean().tail(12).reset_index()
            line_labels = [str(x) for x in trend_df['date'].tolist()]
            line_data   = [round(safe_float(x), 1) for x in trend_df[feature].tolist()]
        else:
            line_labels = [str(i) for i in range(1, 11)]
            line_data   = [0.0] * 10

        # --- Feature Means by Cluster (bar chart) ---
        bar_data, cluster_order = {}, []
        if 'cluster' in df.columns:
            df_c2 = df.dropna(subset=['cluster']).copy()
            if not df_c2.empty:
                df_c2['cluster'] = df_c2['cluster'].astype(int)
                # Select top 4 safe numeric columns excluding common irrelevant ones
                display_cols = [c for c in safe_cols if c.lower() not in ['age', 'distraction_level', 'session_duration']][:4]
                sorted_clusters = sorted(df_c2['cluster'].unique())
                cluster_order = [c_names.get(int(k), str(k)) for k in sorted_clusters]
                
                if display_cols:
                    means_df = df_c2.groupby('cluster')[display_cols].mean().reindex(sorted_clusters)
                    for col in display_cols:
                        cleaned_name = str(col).replace('_', ' ').title()
                        bar_data[cleaned_name] = [round(safe_float(x), 1) for x in means_df[col].tolist()]

        return jsonify({
            "pie_labels":    pie_labels,
            "pie_data":      pie_data,
            "line_labels":   line_labels,
            "line_data":     line_data,
            "bar_data":      bar_data,
            "cluster_order": cluster_order
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/api/eda_data')
def eda_data():
    if 'user_id' not in session: return jsonify({"error": "Unauthorized"}), 401
    df = load_data()
    # Calculate simple correlation matrix
    cols = ['study_hours', 'quiz_score', 'distraction_level', 'session_duration']
    corr_matrix = df[cols].corr().round(2).to_dict()
    return jsonify({"correlations": corr_matrix, "columns": cols})


@app.route('/api/student_lookup/<student_id>')
def student_lookup(student_id):
    if 'user_id' not in session: return jsonify({"error": "Unauthorized"}), 401
    try:
        df = load_data()
        if 'student_id' not in df.columns:
            return jsonify({"error": "Dataset column 'student_id' not found"}), 500
            
        # Case-insensitive search
        student_data = df[df['student_id'].astype(str).str.lower() == str(student_id).lower()].tail(1)
        
        if student_data.empty:
            return jsonify({"error": f"Student ID '{student_id}' not found in records"}), 404
            
        res = student_data.to_dict('records')[0]
        
        # Clean for JSON
        for k, v in res.items():
            if pd.isna(v): res[k] = None
            elif isinstance(v, (pd.Timestamp, datetime.date)): res[k] = str(v)
            elif isinstance(v, float): res[k] = round(v, 2)
            
        c_names = {0: "Focused Achiever", 1: "Balanced Learner", 2: "Struggling Learner"}
        res['cluster_name'] = c_names.get(int(res.get('cluster', -1)), "Unassigned")
        return jsonify(res)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/assess', methods=['GET', 'POST'])
def assess():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    recommendation = None
    if request.method == 'POST':
        study_hours = float(request.form['study_hours'])
        quiz_score = float(request.form['quiz_score'])
        distraction_level = int(request.form['distraction_level'])
        session_duration = int(request.form['session_duration'])
        night_preference = request.form['night_preference']
        subject = request.form['subject']
        
        # Predict using ML model
        try:
            cluster_id, predicted_score = predict_cluster_and_score(study_hours, quiz_score, distraction_level, session_duration, night_preference)
            recommendation = get_recommendation(cluster_id, subject)
            recommendation['predicted_score'] = predicted_score
            
            # Auto-save to CSV dataset
            new_row = pd.DataFrame([{
                "student_id": session['student_id'],
                "study_hours": study_hours,
                "quiz_score": quiz_score,
                "distraction_level": distraction_level,
                "session_duration": session_duration,
                "night_preference": night_preference,
                "subject": subject,
                "date": datetime.datetime.now().strftime("%Y-%m-%d"),
                "cluster": cluster_id
            }])
            df = load_data()
            df = pd.concat([df, new_row], ignore_index=True)
            df.to_csv(CSV_PATH, index=False)
            
            # Save to SQLite
            conn = get_db_connection()
            conn.execute('''INSERT INTO study_logs 
                            (student_id, study_hours, quiz_score, distraction_level, session_duration, night_preference, subject, date)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                         (session['student_id'], study_hours, quiz_score, distraction_level, session_duration, night_preference, subject, datetime.datetime.now().strftime("%Y-%m-%d")))
            conn.commit()
            conn.close()
            
            flash("Log saved successfully. Here is your AI Plan!", "success")
        except Exception as e:
            flash(f"Error making prediction: {e}. Has the model been trained?", "danger")
            
    return render_template('assess.html', recommendation=recommendation)

@app.route('/dataset')
def dataset():
    if 'user_id' not in session: return redirect(url_for('login'))
    df = load_data()
    # pass records to template for table viewing
    columns = df.columns.tolist()
    records = df.tail(100).to_dict('records') # Show last 100 for perf
    return render_template('dataset.html', records=records, columns=columns)
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    accuracy_score = None
    total_students = None
    training_results = None
        
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'quick_train':
            try:
                training_results = train_model(train_type='quick')
                flash("Quick Train Complete: Real-time cluster weights updated.", "success")
            except Exception as e:
                flash(f"Error retraining model: {e}", "danger")
        elif action == 'full_train':
            try:
                # Still assigning to training_results so the scatter visualizer can show the denser points and 100% accuracy
                training_results = train_model(train_type='full')
                accuracy_score = training_results.get('r2_score')
                total_students = training_results.get('total_students')
                flash("Full Train Complete: Deep Learning clusters evaluated.", "success")
            except Exception as e:
                flash(f"Error during Full Train: {e}", "danger")
        elif action == 'upload':
            file = request.files.get('csv_file')
            if file and file.filename.endswith('.csv'):
                file.save(CSV_PATH)
                flash("Dataset uploaded and replaced! Click Retrain to update AI models.", "info")
            else:
                flash("Invalid file format. Please upload a CSV.", "warning")

    # ---- Compute System Metrics ----
    df = load_data()
    total_records = len(df)
    total_cols    = len(df.columns)
    
    # File sizes
    def fsize(path):
        if os.path.exists(path):
            s = os.path.getsize(path)
            return f"{round(s/1024, 1)} KB" if s < 1_048_576 else f"{round(s/1_048_576,1)} MB"
        return "Not Found"
    
    from model import MODEL_PATH, SCALER_PATH, PCA_PATH, SCORE_PREDICTOR_PATH as SP_PATH
    sys_metrics = {
        "kmeans_status":    "Online"    if os.path.exists(MODEL_PATH)    else "Missing",
        "scaler_status":    "Online"    if os.path.exists(SCALER_PATH)   else "Missing",
        "pca_status":       "Online"    if os.path.exists(PCA_PATH)      else "Missing",
        "predictor_status": "Online"    if os.path.exists(SP_PATH)       else "Missing",
        "csv_status":       "Mounted"   if os.path.exists(CSV_PATH)      else "Missing",
        "kmeans_size":      fsize(MODEL_PATH),
        "predictor_size":   fsize(SP_PATH),
        "csv_size":         fsize(CSV_PATH),
        "total_records":    total_records,
        "total_cols":       total_cols,
    }
    
    # Per-cluster distribution
    cluster_stats = {}
    if 'cluster' in df.columns:
        c_names = {0: "Focused Achiever", 1: "Balanced Learner", 2: "Struggling Learner"}
        counts = df['cluster'].value_counts()
        for k, v in counts.items():
            cluster_stats[c_names.get(k, str(k))] = int(v)
    
    # Academic score averages
    score_metrics = {}
    for col in ['attendance', 'midterm_score', 'final_score', 'assignment_score',
                'quiz_score', 'study_hours', 'stress_level', 'sleep_hours']:
        if col in df.columns:
            score_metrics[col.replace('_', ' ').title()] = round(float(df[col].mean()), 1)
    
    # Score distribution bands
    if 'quiz_score' in df.columns:
        high   = int((df['quiz_score'] >= 80).sum())
        medium = int(((df['quiz_score'] >= 60) & (df['quiz_score'] < 80)).sum())
        low    = int((df['quiz_score'] < 60).sum())
    else:
        high = medium = low = 0
    
    return render_template('admin.html',
                           accuracy_score=accuracy_score,
                           total_students=total_students,
                           sys_metrics=sys_metrics,
                           cluster_stats=cluster_stats,
                           score_metrics=score_metrics,
                           training_results=training_results,
                           score_bands={"High (80+)": high, "Medium (60-79)": medium, "Low (<60)": low})

if __name__ == '__main__':
    # Initial setup
    if not os.path.exists(CSV_PATH):
        print("Generating initial dataset and training models...")
        train_model()
    # Run server
    app.run(debug=True, port=5000)
