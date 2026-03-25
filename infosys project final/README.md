# 📊 Student Performance Intelligence Dashboard

A comprehensive, interactive web-based dashboard that combines advanced analytics, predictive modeling, student clustering, and real-time tracking for educational performance monitoring.

## 🌟 Features

### 1. **📊 Dashboard Overview**
   - Real-time KPIs with key metrics
   - Interactive filters (Quiz Score, Study Hours, Attendance)
   - Multiple data visualizations:
     - Score distribution histograms
     - Study hours vs performance scatter plots
     - Attendance rate analysis
     - Performance category breakdowns

### 2. **📈 Advanced Analytics**
   - **Correlation Matrix**: Understand relationships between features
   - **Performance Predictions**: Linear Regression & Random Forest models
   - **Feature Importance**: Identify key factors affecting performance
   - **Trend Analysis**: Analyze patterns across different metrics
   - Model validation with cross-validation scores

### 3. **🤖 Student Clustering**
   - Intelligent K-Means clustering analysis
   - Customizable number of clusters (2-6)
   - Cluster distribution visualization
   - 3D PCA-based cluster visualization
   - Detailed cluster profiles and characteristics
   - Radar charts for cluster comparison

### 4. **📚 Study Recommendations**
   - Personalized recommendations based on student performance
   - Subject-specific guidance tailored to learning clusters
   - Customized study plans with actionable insights
   - Performance analysis vs. class average
   - AI-powered recommendations engine

### 5. **⏱️ Study Tracker**
   - Log study sessions with multiple parameters:
     - Date and time of study
     - Study duration
     - Subject studied
     - Distraction level
     - Quiz/test scores
     - Energy and focus levels
   - View study history
   - Session analytics:
     - Total study time
     - Average session duration
     - Study time by subject
     - Focus level vs. performance correlation

### 6. **👥 Admin Panel**
   - Data management and dataset overview
   - Dataset statistics and summaries
   - Full dataset viewer with customizable row count
   - Export functionality (CSV & Excel)
   - Dashboard settings configuration
   - Automated report generation:
     - Student performance summaries
     - Cluster analysis reports
     - Study effectiveness reports
     - Attendance & engagement reports

## 🎨 Design Highlights

- **Modern UI**: Clean, professional interface with gradient backgrounds
- **Responsive Layout**: Optimized for different screen sizes
- **Interactive Charts**: Plotly-based interactive visualizations
- **Color-Coded Metrics**: Easy identification of performance levels
- **Custom CSS**: Professional styling with consistent design language
- **Intuitive Navigation**: Sidebar-based page navigation

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or navigate to the project directory**:
```bash
cd c:\Users\aklin\OneDrive\Desktop\module_4
```

2. **Install required packages**:
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install streamlit pandas numpy matplotlib seaborn scikit-learn plotly openpyxl
```

### Running the Dashboard

1. **Ensure your dataset file exists**:
   - Place `Students Performance Dataset.csv` in the same directory as `dashboard.py`

2. **Start the Streamlit application**:
```bash
streamlit run dashboard.py
```

3. **Access the dashboard**:
   - Open your browser to `http://localhost:8501`
   - The dashboard will automatically load with all features

## 📊 Required Dataset Format

Your CSV file should contain the following columns:
- `Quiz_Score` (numeric: 0-100)
- `Study_Hours` (numeric: 0-24)
- `Attendance` (numeric: 0-100)
- Other numeric columns for comprehensive analysis

Example:
```
Student_ID,Quiz_Score,Study_Hours,Attendance,...
1,85,5.5,95,...
2,72,4.0,88,...
```

## 📁 File Structure

```
module_4/
├── dashboard.py                          # Main dashboard application
├── module1.py, module2.py, module3.py, module4.py  # Original modules (reference)
├── Students Performance Dataset.csv      # Your data file
├── student_data.csv                     # Generated study logs (auto-created)
├── requirements.txt                     # Python dependencies
└── README.md                            # This file
```

## 🎯 Usage Guide

### Dashboard Overview
- Use sidebar filters to narrow down student populations
- View comprehensive KPIs updated in real-time
- Explore various visualizations to understand student performance

### Advanced Analytics
- Switch between different analysis types in the sidebar
- Correlation matrix shows which factors most influence scores
- Predictions help identify at-risk students
- Feature importance reveals key success factors

### Student Clustering
- Adjust number of clusters to segment students differently
- View cluster characteristics through radar charts
- Explore 3D visualization for deeper insights
- Check sample students from each cluster

### Study Recommendations
- Select a student to view personalized insights
- Get subject-specific recommendations
- Receive customized study plans
- Track progress against class averages

### Study Tracker
- Log study sessions with comprehensive details
- View historical study patterns
- Analyze correlation between focus and performance
- Export study data for external analysis

### Admin Panel
- Manage and view complete dataset
- Generate comprehensive reports
- Download data in multiple formats
- Configure dashboard settings

## 📊 Key Metrics

- **Quiz Score**: Student assessment performance (0-100)
- **Study Hours**: Weekly study commitment
- **Attendance**: Class attendance percentage
- **Cluster**: Student segmentation group
- **Performance Level**: High/Medium/Low categorization

## 🔍 Analysis Capabilities

- Statistical correlation analysis
- Predictive performance modeling
- Intelligent student segmentation
- Trend identification
- Performance benchmarking
- Personalized recommendations
- Study effectiveness tracking

## ⚙️ Technical Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Machine Learning**: Scikit-learn
- **Visualization**: Plotly, Matplotlib, Seaborn
- **Data Export**: OpenPyXL (Excel support)

## 🎓 Educational Use Cases

1. **Identify at-risk students** early for intervention
2. **Recognize high performers** for advanced opportunities
3. **Analyze study patterns** to improve learning recommendations
4. **Track individual progress** over time
5. **Benchmark student performance** against peers
6. **Generate actionable insights** for educators
7. **Support personalized learning** paths

## 💡 Tips & Best Practices

1. **Data Quality**: Ensure your CSV has consistent, clean data
2. **Regular Updates**: Update the dataset periodically for fresh insights
3. **Use Filters**: Leverage the filtering system to focus on specific groups
4. **Review Reports**: Use admin panel reports for decision-making
5. **Track Progress**: Log study sessions regularly for better recommendations

## 🐛 Troubleshooting

### Dashboard won't load
- Check that all required packages are installed
- Verify the CSV file is in the correct directory
- Ensure file names match exactly (case-sensitive on some systems)

### Missing visualizations
- Confirm your CSV has numeric columns
- Check that column names match the expected format
- Try restarting the Streamlit app

### Export issues
- Ensure you have write permissions in the directory
- Check available disk space
- Try the CSV export if Excel export fails

## 📝 Notes

- Study logs are automatically saved to `student_data.csv`
- The dashboard caches data for better performance
- Filters are applied in real-time across all visualizations
- Clustering is recalculated each time cluster number changes

## 🤝 Contributing

To improve this dashboard:
1. Identify areas for enhancement
2. Modify the source code
3. Test your changes thoroughly
4. Document any new features

## 📄 License

This project is designed for educational purposes.

## 🎉 Enjoy Your Dashboard!

This comprehensive analytics platform provides educators and administrators with powerful tools to understand and support student success. Use the insights to make data-driven decisions and personalize the learning experience.

---

**Questions?** Review the inline code comments or reach out to the development team.

**Last Updated**: 2024
