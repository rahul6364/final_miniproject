import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
import sqlite3
from pathlib import Path
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# =============================================================================
# DATABASE SETUP - Import from Excel Files
# =============================================================================

class RealScholarshipDatabase:
    """Real-world database that imports from Excel files"""
    
    def __init__(self, db_path='scholarships_real.db'):
        self.db_path = db_path
        self.conn = None
        self.create_tables()
    
    def get_connection(self):
        """Get database connection with WAL and timeout to reduce lock errors"""
        conn = sqlite3.connect(self.db_path, timeout=30, check_same_thread=False)
        try:
            conn.execute('PRAGMA journal_mode=WAL;')
            conn.execute('PRAGMA synchronous=NORMAL;')
        except Exception:
            pass
        return conn
    
    def create_tables(self):
        """Create database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Main scholarships table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS scholarships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            provider TEXT,
            amount INTEGER,
            description TEXT,
            eligibility_criteria TEXT,
            application_link TEXT,
            deadline DATE,
            
            -- Eligibility filters
            max_income INTEGER,
            min_percentage REAL,
            eligible_communities TEXT,
            eligible_genders TEXT,
            eligible_states TEXT,
            disability_support BOOLEAN,
            sports_quota BOOLEAN,
            
            -- Metadata
            source_file TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
        ''')
        
        # Student applications tracking
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_profile TEXT,
            results_count INTEGER,
            search_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        conn.commit()
        
        # Performance indexes for faster filtering on large datasets
        # Skip creating indexes if database is busy/locked; they can be created later via maintenance
        try:
            # Ensure uniqueness of scholarship entries per source to prevent duplicates
            cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS uq_scholarship_unique ON scholarships(name, provider, source_file)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_scholarships_active ON scholarships(is_active)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_scholarships_income ON scholarships(max_income)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_scholarships_disability ON scholarships(disability_support)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_scholarships_sports ON scholarships(sports_quota)")
            # Note: LIKE queries on TEXT columns won't fully use indexes, but presence helps when combined with other filters
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_scholarships_gender ON scholarships(eligible_genders)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_scholarships_communities ON scholarships(eligible_communities)")
            conn.commit()
        except sqlite3.OperationalError:
            # Database is locked; proceed without creating indexes now
            pass
        conn.close()
    
    def import_from_excel_folder(self, folder_path='data/'):
        """Import ALL Excel files from a folder into database"""
        
        folder = Path(folder_path)
        excel_files = list(folder.glob('*.xlsx')) + list(folder.glob('*.xls'))
        
        if not excel_files:
            st.error(f"❌ No Excel files found in {folder_path}")
            return 0
        
        conn = self.get_connection()
        total_imported = 0
        
        for excel_file in excel_files:
            try:
                # Read Excel file
                df = pd.read_excel(excel_file)
                df = self._normalize_excel_dataframe(df)
                
                st.info(f"📊 Processing: {excel_file.name} ({len(df)} rows)")
                
                # Map Excel columns to database fields
                # Adjust these mappings based on your Excel structure
                seen_keys = set()  # avoid duplicates within this file
                for _, row in df.iterrows():
                    try:
                        # Extract scholarship data from Excel row
                        scholarship_data = self.extract_scholarship_from_row(row, excel_file.name)
                        unique_key = (scholarship_data['name'], scholarship_data['provider'], excel_file.name)
                        if unique_key in seen_keys:
                            continue
                        seen_keys.add(unique_key)
                        
                        # Insert into database
                        cursor = conn.cursor()
                        cursor.execute('''
                        INSERT OR IGNORE INTO scholarships (
                            name, provider, amount, description, eligibility_criteria,
                            application_link, deadline, max_income, min_percentage,
                            eligible_communities, eligible_genders, eligible_states,
                            disability_support, sports_quota, source_file
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            scholarship_data['name'],
                            scholarship_data['provider'],
                            scholarship_data['amount'],
                            scholarship_data['description'],
                            scholarship_data['eligibility_criteria'],
                            scholarship_data['application_link'],
                            scholarship_data['deadline'],
                            scholarship_data['max_income'],
                            scholarship_data['min_percentage'],
                            scholarship_data['eligible_communities'],
                            scholarship_data['eligible_genders'],
                            scholarship_data['eligible_states'],
                            scholarship_data['disability_support'],
                            scholarship_data['sports_quota'],
                            excel_file.name
                        ))
                        
                        total_imported += 1
                        
                    except Exception as e:
                        st.warning(f"⚠️ Skipped row in {excel_file.name}: {e}")
                        continue
                
            except Exception as e:
                st.error(f"❌ Error reading {excel_file.name}: {e}")
                continue
        
        conn.commit()
        conn.close()
        
        return total_imported

    def _normalize_excel_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize various Excel layouts into row-wise scholarships.
        Handles cases where the first column has field names and each subsequent column is a scholarship (transpose).
        """
        if df is None or df.empty:
            return pd.DataFrame()
        # Drop completely empty rows/cols early
        df = df.dropna(how='all').copy()
        df = df.loc[:, df.notna().any()].copy()
        # Heuristic: if the first column contains many key-like labels, transpose
        possible_keys = {
            'scholarship name', 'name', 'scheme name', 'title', 'provider', 'organization',
            'amount', 'eligibility', 'application link', 'deadline', 'income', 'category', 'gender', 'state'
        }
        try:
            first_col = str(df.columns[0])
            first_col_values = set(str(x).strip().lower() for x in df.iloc[:, 0].dropna().head(20).values)
            key_overlap = len(first_col_values & possible_keys)
            if key_overlap >= 2 and df.shape[1] > 2:
                # Treat first column as field names; transpose
                df = df.set_index(df.columns[0]).T.reset_index(drop=True)
        except Exception:
            pass
        # Standardize column names
        df.columns = [str(c).strip() for c in df.columns]
        # Remove columns that are completely empty or named 'Unnamed: ...'
        df = df.loc[:, [not str(c).lower().startswith('unnamed') for c in df.columns]]
        # Drop rows without any meaningful text in name/description-like fields
        candidate_name_cols = [c for c in df.columns if str(c).lower() in ['scholarship name', 'name', 'scheme name', 'title']]
        if candidate_name_cols:
            df = df[df[candidate_name_cols].notna().any(axis=1)]
        # Final cleanup
        return df.fillna("")
    
    def extract_scholarship_from_row(self, row, source_file):
        """Extract scholarship data from Excel row - CUSTOMIZE THIS for your Excel structure"""
        
        # TODO: Adjust these column names to match YOUR Excel files
        # This is a flexible approach that handles different column naming
        
        def safe_get(possible_names, default=''):
            """Try multiple possible column names"""
            for name in possible_names:
                if name in row.index and pd.notna(row[name]):
                    return str(row[name])
            return default
        
        def safe_get_int(possible_names, default=0):
            """Get integer value"""
            value = safe_get(possible_names, default)
            try:
                # Handle formats like "₹5,00,000" or "5 Lakh"
                value = str(value).replace('₹', '').replace(',', '').replace(' ', '')
                if 'lakh' in value.lower():
                    num = float(value.lower().split('lakh')[0])
                    return int(num * 100000)
                elif 'crore' in value.lower():
                    num = float(value.lower().split('crore')[0])
                    return int(num * 10000000)
                return int(float(value))
            except:
                return default
        
        # Extract scholarship name - try multiple possible column names
        name = safe_get([
            'Scholarship Name', 'Name', 'scholarship_name', 'SCHOLARSHIP NAME',
            'Scheme Name', 'scheme_name', 'title', 'Title'
        ], f"Scholarship from {source_file}")
        
        # Provider/Organization
        provider = safe_get([
            'Provider', 'Organization', 'Ministry', 'Department',
            'provider', 'organization', 'Funding Agency', 'Sponsor'
        ], 'Government of India')
        
        # Amount
        amount = safe_get_int([
            'Amount', 'Scholarship Amount', 'amount', 'Funding',
            'Financial Support', 'Award Amount'
        ], 100000)
        
        # Description
        description = safe_get([
            'Description', 'Details', 'About', 'description',
            'Eligibility', 'Purpose'
        ], 'Financial assistance for students')
        
        # Application link
        application_link = safe_get([
            'Application Link', 'Link', 'URL', 'Website',
            'application_link', 'Apply Link'
        ], 'https://scholarships.gov.in/')
        
        # Deadline
        deadline = safe_get([
            'Deadline', 'Last Date', 'deadline', 'Application Deadline',
            'Closing Date'
        ], '2025-12-31')
        
        # Max Income
        max_income = safe_get_int([
            'Max Income', 'Income Limit', 'maximum_income',
            'Family Income Limit', 'Income Criteria'
        ], 500000)
        
        # Eligible Communities
        communities = safe_get([
            'Category', 'Community', 'Caste', 'eligible_communities',
            'Reservation', 'Social Category'
        ], 'General,SC/ST,OBC,Minority')
        
        # Gender
        gender = safe_get([
            'Gender', 'gender', 'Eligible Gender', 'Sex'
        ], 'Female,Male')
        
        # States
        states = safe_get([
            'State', 'States', 'Location', 'Region', 'state'
        ], 'All India')
        
        # Disability support
        disability = safe_get([
            'Disability', 'PWD', 'Differently Abled', 'disability'
        ], 'No')
        disability_support = 1 if disability.lower() in ['yes', 'true', '1', 'available'] else 0
        
        # Sports quota
        sports = safe_get([
            'Sports', 'Sports Quota', 'Athletic', 'sports'
        ], 'No')
        sports_quota = 1 if sports.lower() in ['yes', 'true', '1', 'available'] else 0
        
        return {
            'name': name[:500],  # Limit length
            'provider': provider[:200],
            'amount': amount,
            'description': description[:1000],
            'eligibility_criteria': description[:500],
            'application_link': application_link[:500],
            'deadline': deadline,
            'max_income': max_income,
            'min_percentage': 50.0,  # Default
            'eligible_communities': communities,
            'eligible_genders': gender,
            'eligible_states': states,
            'disability_support': disability_support,
            'sports_quota': sports_quota
        }
    
    def get_matching_scholarships(self, student_profile):
        """Get scholarships matching student criteria"""
        conn = self.get_connection()
        
        query = """
        SELECT DISTINCT 
            name, provider, amount, description, eligibility_criteria,
            application_link, deadline, max_income, min_percentage,
            eligible_communities, eligible_genders, eligible_states,
            disability_support, sports_quota, source_file
        FROM scholarships 
        WHERE is_active = 1
        AND max_income >= ?
        """
        
        params = [student_profile['income']]
        
        # Community filter
        if student_profile['community'] != 'General':
            query += " AND (eligible_communities LIKE ? OR eligible_communities LIKE '%General%')"
            params.append(f"%{student_profile['community']}%")
        
        # Gender filter
        query += " AND (eligible_genders LIKE ? OR eligible_genders LIKE '%Any%')"
        params.append(f"%{student_profile['gender']}%")
        
        # Disability filter
        if student_profile.get('has_disability'):
            query += " AND disability_support = 1"
        
        # Sports filter
        if not student_profile.get('sports_participation'):
            query += " AND sports_quota = 0"
        
        # Protect against massive result sets by limiting rows
        query += " LIMIT 1000"
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df
    
    def get_all_scholarships(self):
        """Get all active scholarships"""
        conn = self.get_connection()
        df = pd.read_sql_query(
            """
            SELECT DISTINCT 
                name, provider, amount, description, eligibility_criteria,
                application_link, deadline, max_income, min_percentage,
                eligible_communities, eligible_genders, eligible_states,
                disability_support, sports_quota, source_file
            FROM scholarships WHERE is_active = 1
            """,
            conn
        )
        conn.close()
        return df
    
    def get_total_count(self):
        """Fast total count of active scholarships"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM scholarships WHERE is_active = 1")
        total = cursor.fetchone()[0]
        conn.close()
        return total

    def get_total_amount(self):
        """Total amount across active scholarships"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(amount) FROM scholarships WHERE is_active = 1")
        total_amount = cursor.fetchone()[0] or 0
        conn.close()
        return total_amount

    def get_by_file_stats(self):
        """Group-by source file stats (deferred to avoid blocking initial render)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT source_file, COUNT(*) as count 
            FROM scholarships 
            WHERE is_active = 1 
            GROUP BY source_file
            """
        )
        result = cursor.fetchall()
        conn.close()
        return result

# =============================================================================
# ML MODEL HANDLER
# =============================================================================

class MLModelHandler:
    def __init__(self):
        self.model = None
        self.feature_names = None
        self.load_model()
    
    def load_model(self):
        """Load ML model from multiple possible locations"""
        possible_paths = [
            'scholarship_model_quick.pkl',
            'production/scholarship_model_quick.pkl',
            '../scholarship_model_quick.pkl',
            'final_scholarship_model.pkl',
            'production/final_scholarship_model.pkl'
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                try:
                    data = joblib.load(path)
                    self.model = data['model']
                    self.feature_names = data['feature_names']
                    st.success(f"✅ Model loaded from: {path}")
                    return True
                except Exception as e:
                    continue
        
        st.warning("⚠️ ML Model not found. Using rule-based matching only.")
        return False
    
    def predict_probability(self, student_profile):
        """Predict scholarship success probability"""
        if not self.model:
            return 0.5
        
        try:
            ml_input = {
                'gender_encoded': 0 if student_profile['gender'] == 'Female' else 1,
                'community_encoded': {'General': 0, 'Minority': 1, 'OBC': 2, 'SC/ST': 3}.get(student_profile['community'], 0),
                'religion_encoded': {'Christian': 0, 'Hindu': 1, 'Muslim': 2, 'Others': 3}.get(student_profile.get('religion', 'Hindu'), 1),
                'location_encoded': 0 if student_profile.get('location', 'In-State') == 'In-State' else 1,
                'has_disability_binary': 1 if student_profile.get('has_disability') else 0,
                'sports_participation_binary': 1 if student_profile.get('sports_participation') else 0,
                'income_numerical': student_profile['income']
            }
            
            input_df = pd.DataFrame([ml_input])[self.feature_names]
            return self.model.predict_proba(input_df)[0, 1]
        except:
            return 0.5

# =============================================================================
# RECOMMENDATION ENGINE
# =============================================================================

class ScholarshipRecommender:
    def __init__(self, db):
        self.db = db
        self.ml_model = MLModelHandler()
    
    def calculate_match_score(self, student_profile, scholarship):
        """Calculate comprehensive match score"""
        score = 0
        
        # Income eligibility (35 points)
        if student_profile['income'] <= scholarship['max_income']:
            score += 35
        else:
            ratio = scholarship['max_income'] / student_profile['income']
            score += max(0, ratio * 35)
        
        # Community match (25 points)
        communities = str(scholarship['eligible_communities']).split(',')
        if any(student_profile['community'] in c for c in communities):
            score += 25
        elif 'General' in communities:
            score += 15
        
        # Gender match (15 points)
        genders = str(scholarship['eligible_genders']).split(',')
        if any(student_profile['gender'] in g for g in genders):
            score += 15
        
        # Disability bonus (15 points)
        if student_profile.get('has_disability') and scholarship['disability_support']:
            score += 15
        
        # Sports bonus (10 points)
        if student_profile.get('sports_participation'):
            if scholarship['sports_quota']:
                score += 10
            else:
                score += 5
        
        # ML probability multiplier
        ml_prob = self.ml_model.predict_probability(student_profile)
        final_score = (score / 100) * ml_prob * 100
        
        return min(final_score, 100)
    
    def get_recommendations(self, student_profile):
        """Get personalized recommendations"""
        matching_scholarships = self.db.get_matching_scholarships(student_profile)
        
        if matching_scholarships.empty:
            return []
        
        recommendations = []
        for _, scholarship in matching_scholarships.iterrows():
            match_score = self.calculate_match_score(student_profile, scholarship)
            
            if match_score >= 15:
                recommendations.append({
                    'scholarship': scholarship.to_dict(),
                    'match_score': match_score
                })
        
        recommendations.sort(key=lambda x: x['match_score'], reverse=True)
        return recommendations

# =============================================================================
# STREAMLIT APP
# =============================================================================

def main():
    st.set_page_config(
        page_title="Real Scholarship Finder",
        page_icon="🎓",
        layout="wide"
    )
    
    st.title("🎓 Real-World Scholarship Finder & Recommender")
    st.markdown("**Powered by Your Excel Data + Machine Learning**")
    
    # Initialize database
    db = RealScholarshipDatabase()
    
    # Check if database needs to be populated (use fast count to avoid blocking UI)
    total_scholarships = db.get_total_count()
    
    if total_scholarships == 0:
        st.warning("📊 Database is empty. Please import your Excel files.")
        
        with st.expander("⚙️ SETUP: Import Excel Files", expanded=True):
            st.markdown("""
            ### Instructions:
            1. Place all your Excel files in the `data/` folder
            2. Click 'Import Excel Files' below
            3. Wait for import to complete
            4. Start using the system!
            
            **Your Excel files should contain scholarship information with columns like:**
            - Scholarship Name, Provider, Amount, Eligibility, etc.
            """)
            
            data_folder = st.text_input("Excel Files Folder Path", value="data/")
            
            if st.button("🚀 Import Excel Files", type="primary"):
                with st.spinner("Importing scholarships from Excel files..."):
                    imported_count = db.import_from_excel_folder(data_folder)
                
                if imported_count > 0:
                    st.success(f"✅ Successfully imported {imported_count} scholarships!")
                    st.rerun()
                else:
                    st.error("❌ No scholarships imported. Check your Excel files and folder path.")
            
            return
    
    # Display statistics (compute heavy parts lazily)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📚 Total Scholarships", total_scholarships)
    
    with col2:
        total_amount = db.get_total_amount()
        st.metric("💰 Total Value", f"₹{total_amount:,}")
    
    with col3:
        # Defer group-by until user expands the section
        st.metric("📁 Source Files", "—")
    
    with col4:
        if st.button("🔄 Refresh Database"):
            st.rerun()
    
    # Show source file breakdown (deferred heavy query)
    with st.expander("📊 Scholarships by Source File"):
        by_file = db.get_by_file_stats()
        file_data = pd.DataFrame(by_file, columns=['Excel File', 'Count'])
        st.dataframe(file_data, use_container_width=True)
    
    # Initialize recommender
    recommender = ScholarshipRecommender(db)
    
    # Student Profile Form
    st.sidebar.header("📝 Your Profile")
    
    gender = st.sidebar.selectbox("Gender", ["Female", "Male"])
    community = st.sidebar.selectbox("Community", ["General", "SC/ST", "OBC", "Minority"])
    religion = st.sidebar.selectbox("Religion", ["Hindu", "Muslim", "Christian", "Others"])
    location = st.sidebar.selectbox("Location", ["In-State", "Out-of-State"])
    
    has_disability = st.sidebar.checkbox("I have a disability")
    sports_participation = st.sidebar.checkbox("I participate in sports")
    
    income = st.sidebar.number_input(
        "Annual Family Income (₹)",
        min_value=0,
        max_value=5000000,
        value=200000,
        step=10000
    )
    
    if st.sidebar.button("🔍 Find Scholarships", type="primary"):
        student_profile = {
            'gender': gender,
            'community': community,
            'religion': religion,
            'location': location,
            'has_disability': has_disability,
            'sports_participation': sports_participation,
            'income': income
        }
        
        with st.spinner("Analyzing your profile and matching scholarships..."):
            recommendations = recommender.get_recommendations(student_profile)
        
        st.session_state['recommendations'] = recommendations
        st.session_state['student_profile'] = student_profile
    
    # Display Results
    if 'recommendations' in st.session_state:
        recommendations = st.session_state['recommendations']
        
        if recommendations:
            st.success(f"🎉 Found {len(recommendations)} matching scholarships from your database!")
            
            # Summary metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                excellent = len([r for r in recommendations if r['match_score'] >= 70])
                st.metric("🌟 Excellent Matches", excellent)
            with col2:
                total_value = sum([r['scholarship']['amount'] for r in recommendations[:5]])
                st.metric("💰 Top 5 Value", f"₹{total_value:,}")
            with col3:
                avg_score = np.mean([r['match_score'] for r in recommendations])
                st.metric("📊 Avg Match", f"{avg_score:.1f}%")
            
            # Display recommendations
            for i, rec in enumerate(recommendations[:20], 1):  # Show top 20
                s = rec['scholarship']
                score = rec['match_score']
                
                with st.expander(f"#{i} {s['name']} ({score:.1f}% match)", expanded=(i <= 3)):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(f"**Provider:** {s['provider']}")
                        st.markdown(f"**Description:** {s['description']}")
                        st.markdown(f"💰 **Amount:** ₹{s['amount']:,}")
                        st.markdown(f"📅 **Deadline:** {s['deadline']}")
                        st.markdown(f"📊 **Max Income:** ₹{s['max_income']:,}")
                        st.markdown(f"📁 **Source:** {s['source_file']}")
                        
                        if pd.notna(s.get('application_link')):
                            st.link_button("🔗 Apply Now", s['application_link'])
                    
                    with col2:
                        fig = go.Figure(go.Indicator(
                            mode="gauge+number",
                            value=score,
                            title={'text': "Match"},
                            gauge={
                                'axis': {'range': [None, 100]},
                                'bar': {'color': 'green' if score >= 70 else 'orange' if score >= 50 else 'red'}
                            }
                        ))
                        fig.update_layout(height=200)
                        st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("😔 No matching scholarships found. Try adjusting your criteria.")
    
    else:
        st.info("👈 Fill your profile and click 'Find Scholarships' to get personalized recommendations from your Excel database!")
        
        # Show sample scholarships
        st.subheader("📋 Sample Scholarships in Database")
        sample = db.get_all_scholarships().head(10)
        st.dataframe(sample[['name', 'provider', 'amount', 'deadline', 'source_file']], use_container_width=True)

if __name__ == "__main__":
    main()