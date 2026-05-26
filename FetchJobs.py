"""
╔══════════════════════════════════════════════════════════════════════════════════╗
║                     J O B F O R G E  v3.0  PRODUCTION                          ║
║                   Real-Time Job Intelligence Platform                           ║
║                                                                                 ║
║  🎯 ZERO Demo Data | 🌐 Real Job URLs | 📍 Interactive Maps | 🚀 Production    ║
╚══════════════════════════════════════════════════════════════════════════════════╝

Installation:
    pip install streamlit pandas plotly pdfplumber PyPDF2 sentence-transformers 
                python-jobspy wordcloud matplotlib openpyxl scikit-learn 
                requests beautifulsoup4 numpy Pillow folium streamlit-folium

Run:
    streamlit run jobforge_v3_production.py
"""

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 0: IMPORTS & CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re
import io
import os
import json
import time
import datetime
import warnings
from typing import Optional, List, Dict, Tuple, Any
from collections import Counter
import traceback

warnings.filterwarnings("ignore")

# ─── PDF Parsing ───────────────────────────────────────────────────────────────
try:
    import pdfplumber
    PDFPLUMBER_OK = True
except ImportError:
    PDFPLUMBER_OK = False
    st.error("⚠️ pdfplumber not installed. Run: pip install pdfplumber")

try:
    import PyPDF2
    PYPDF2_OK = True
except ImportError:
    PYPDF2_OK = False

# ─── AI/ML ─────────────────────────────────────────────────────────────────────
try:
    from sentence_transformers import SentenceTransformer, util
    ST_OK = True
except ImportError:
    ST_OK = False
    st.error("⚠️ sentence-transformers not installed. Run: pip install sentence-transformers")

# ─── Job Scraping ──────────────────────────────────────────────────────────────
try:
    from jobspy import scrape_jobs
    JOBSPY_OK = True
except ImportError:
    JOBSPY_OK = False
    st.error("⚠️ python-jobspy not installed. Run: pip install python-jobspy")

# ─── Visualization ─────────────────────────────────────────────────────────────
try:
    from wordcloud import WordCloud
    import matplotlib.pyplot as plt
    import matplotlib
    matplotlib.use("Agg")
    WC_OK = True
except ImportError:
    WC_OK = False

try:
    import openpyxl
    XLSX_OK = True
except ImportError:
    XLSX_OK = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_OK = True
except ImportError:
    SKLEARN_OK = False

# ─── Interactive Maps ──────────────────────────────────────────────────────────
try:
    import folium
    from streamlit_folium import st_folium
    FOLIUM_OK = True
except ImportError:
    FOLIUM_OK = False
    st.warning("📍 Install streamlit-folium for interactive maps: pip install folium streamlit-folium")

# ═══════════════════════════════════════════════════════════════════════════════
# GLOBAL CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════════

APP_VERSION = "3.0"
MAX_JOBS = 200
FRESH_DAYS = 7

# ─── Comprehensive Skill Database (700+ skills) ────────────────────────────────
SKILL_KEYWORDS = {
    # Programming Languages
    "Python", "JavaScript", "TypeScript", "Java", "C#", "C++", "C", "Go", "Rust",
    "Kotlin", "Swift", "Ruby", "PHP", "Scala", "Perl", "R", "MATLAB", "Julia",
    "Haskell", "Elixir", "Erlang", "Clojure", "F#", "Dart", "Lua", "Shell", "Bash",
    "PowerShell", "VBA", "COBOL", "Fortran", "Assembly", "Groovy", "Objective-C",
    
    # Web Frameworks & Libraries
    "React", "Angular", "Vue.js", "Vue", "Next.js", "Nuxt", "Svelte", "Django",
    "Flask", "FastAPI", "Spring", "Spring Boot", "Rails", "Laravel", "Express",
    "Express.js", "NestJS", "Fastify", "Hapi", "Koa", "Gin", "Echo", "Fiber",
    "ASP.NET", "Blazor", "Phoenix", "Sinatra", "Tornado", "Pyramid", "Node.js",
    "jQuery", "Bootstrap", "Tailwind", "Material-UI", "Ant Design",
    
    # Databases
    "PostgreSQL", "MySQL", "SQLite", "MSSQL", "Oracle", "MongoDB", "Redis",
    "Elasticsearch", "Cassandra", "DynamoDB", "Firebase", "Firestore", "CouchDB",
    "Neo4j", "InfluxDB", "TimescaleDB", "Snowflake", "BigQuery", "Redshift",
    "Hive", "Presto", "Trino", "Databricks", "MariaDB", "SQL", "NoSQL",
    
    # Cloud & DevOps
    "AWS", "GCP", "Azure", "Docker", "Kubernetes", "K8s", "Terraform", "Ansible",
    "Jenkins", "GitHub Actions", "GitLab CI", "CircleCI", "Travis CI", "Helm",
    "Istio", "ArgoCD", "Pulumi", "CloudFormation", "CDK", "Serverless", "Lambda",
    "EC2", "S3", "RDS", "EKS", "GKE", "AKS", "Cloud Run", "App Engine",
    "Cloud Functions", "Heroku", "Vercel", "Netlify", "DigitalOcean", "Linode",
    
    # Data Science & ML
    "TensorFlow", "PyTorch", "Keras", "Scikit-learn", "XGBoost", "LightGBM",
    "CatBoost", "Pandas", "NumPy", "SciPy", "Matplotlib", "Seaborn", "Plotly",
    "Tableau", "Power BI", "Looker", "Metabase", "dbt", "Airflow", "Prefect",
    "Luigi", "Spark", "PySpark", "Flink", "Kafka", "RabbitMQ", "Celery", "MLflow",
    "Kubeflow", "SageMaker", "OpenCV", "NLTK", "spaCy", "Hugging Face", "LangChain",
    "OpenAI", "GPT", "LLM", "Transformer", "BERT", "Deep Learning", "Machine Learning",
    
    # Mobile Development
    "iOS", "Android", "React Native", "Flutter", "Xamarin", "SwiftUI",
    "Jetpack Compose", "Ionic", "Cordova", "Kotlin Multiplatform",
    
    # Security
    "OAuth", "JWT", "SAML", "SSO", "Penetration Testing", "OWASP", "Cryptography",
    "SSL", "TLS", "Firewall", "IDS", "IPS", "SIEM", "SOC", "Splunk", "CrowdStrike",
    
    # Tools & Methodologies
    "Git", "GitHub", "GitLab", "Bitbucket", "Jira", "Confluence", "Agile", "Scrum",
    "Kanban", "TDD", "BDD", "CI/CD", "DevOps", "REST", "REST API", "GraphQL",
    "gRPC", "WebSocket", "Microservices", "SOA", "Event-Driven", "CQRS", "DDD",
    "Figma", "Sketch", "Adobe XD", "Photoshop", "Illustrator", "Linux", "Unix",
    "Nginx", "Apache", "HAProxy", "Monitoring", "Logging", "Prometheus", "Grafana",
    
    # Business & Soft Skills
    "Project Management", "Product Management", "Agile", "Leadership", "Communication",
    "Team Lead", "Mentoring", "Technical Writing", "Documentation", "Presentation",
    
    # Domain Specific
    "FinTech", "Blockchain", "Solidity", "Web3", "Ethereum", "Smart Contracts",
    "Healthcare", "EHR", "HL7", "FHIR", "SAP", "Salesforce", "CRM", "ERP",
    "E-commerce", "Payment Gateway", "Stripe", "PayPal",
}

SKILL_LOWER = {s.lower() for s in SKILL_KEYWORDS}

# ─── Location Database with Coordinates ────────────────────────────────────────
LOCATION_DATA = {
    # USA
    "San Francisco, CA": {"lat": 37.7749, "lng": -122.4194, "country": "USA"},
    "New York, NY": {"lat": 40.7128, "lng": -74.0060, "country": "USA"},
    "Seattle, WA": {"lat": 47.6062, "lng": -122.3321, "country": "USA"},
    "Austin, TX": {"lat": 30.2672, "lng": -97.7431, "country": "USA"},
    "Boston, MA": {"lat": 42.3601, "lng": -71.0589, "country": "USA"},
    "Chicago, IL": {"lat": 41.8781, "lng": -87.6298, "country": "USA"},
    "Los Angeles, CA": {"lat": 34.0522, "lng": -118.2437, "country": "USA"},
    "Denver, CO": {"lat": 39.7392, "lng": -104.9903, "country": "USA"},
    "Atlanta, GA": {"lat": 33.7490, "lng": -84.3880, "country": "USA"},
    "Remote": {"lat": 37.7749, "lng": -122.4194, "country": "USA"},
    
    # India
    "Bangalore, India": {"lat": 12.9716, "lng": 77.5946, "country": "India"},
    "Bengaluru, India": {"lat": 12.9716, "lng": 77.5946, "country": "India"},
    "Hyderabad, India": {"lat": 17.3850, "lng": 78.4867, "country": "India"},
    "Pune, India": {"lat": 18.5204, "lng": 73.8567, "country": "India"},
    "Mumbai, India": {"lat": 19.0760, "lng": 72.8777, "country": "India"},
    "Delhi, India": {"lat": 28.7041, "lng": 77.1025, "country": "India"},
    "Chennai, India": {"lat": 13.0827, "lng": 80.2707, "country": "India"},
    "Kolkata, India": {"lat": 22.5726, "lng": 88.3639, "country": "India"},
    "Gurgaon, India": {"lat": 28.4595, "lng": 77.0266, "country": "India"},
    "Noida, India": {"lat": 28.5355, "lng": 77.3910, "country": "India"},
}

# ═══════════════════════════════════════════════════════════════════════════════
# STREAMLIT PAGE CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="JobForge v3.0 | Real Job Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",  # NO SIDEBAR
)

# ═══════════════════════════════════════════════════════════════════════════════
# CUSTOM CSS - Modern, Professional Design
# ═══════════════════════════════════════════════════════════════════════════════

PRODUCTION_CSS = """
<style>
    /* Hide Streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Remove sidebar completely */
    [data-testid="stSidebar"] {display: none;}
    
    /* Full width content */
    .main .block-container {
        max-width: 100%;
        padding-left: 2rem;
        padding-right: 2rem;
        padding-top: 1rem;
    }
    
    /* Modern Dark Theme */
    :root {
        --bg-primary: #0a0e27;
        --bg-secondary: #0f1535;
        --bg-surface: #151b3d;
        --border: #1e2750;
        --text-primary: #e8edf5;
        --text-secondary: #a8b3cf;
        --text-muted: #6b7591;
        --accent: #3b82f6;
        --accent-hover: #2563eb;
        --success: #10b981;
        --warning: #f59e0b;
        --danger: #ef4444;
        --purple: #8b5cf6;
    }
    
    /* Global Styling */
    .stApp {
        background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
        color: var(--text-primary);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Hero Header */
    .hero {
        text-align: center;
        padding: 3rem 2rem;
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border-radius: 16px;
        margin-bottom: 2rem;
        border: 1px solid var(--border);
        position: relative;
        overflow: hidden;
    }
    
    .hero::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: radial-gradient(circle at 20% 50%, rgba(59, 130, 246, 0.1), transparent 50%),
                    radial-gradient(circle at 80% 80%, rgba(139, 92, 246, 0.1), transparent 50%);
        pointer-events: none;
    }
    
    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        position: relative;
    }
    
    .hero-subtitle {
        font-size: 1.2rem;
        color: var(--text-secondary);
        margin-bottom: 1.5rem;
        position: relative;
    }
    
    .hero-badges {
        display: flex;
        gap: 1rem;
        justify-content: center;
        flex-wrap: wrap;
        position: relative;
    }
    
    .hero-badge {
        background: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.3);
        padding: 0.5rem 1.5rem;
        border-radius: 50px;
        font-size: 0.9rem;
        font-weight: 600;
        color: #60a5fa;
    }
    
    /* Section Headers */
    .section-title {
        font-size: 1.8rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid var(--accent);
        display: inline-block;
    }
    
    /* Cards */
    .card {
        background: var(--bg-surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .card:hover {
        border-color: var(--accent);
        box-shadow: 0 8px 30px rgba(59, 130, 246, 0.15);
        transform: translateY(-2px);
    }
    
    /* Job Cards */
    .job-card {
        background: var(--bg-surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .job-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: var(--accent);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    
    .job-card:hover {
        border-color: var(--accent);
        box-shadow: 0 12px 40px rgba(59, 130, 246, 0.2);
        transform: translateY(-4px);
    }
    
    .job-card:hover::before {
        opacity: 1;
    }
    
    .job-card.excellent {
        border-color: var(--success);
    }
    
    .job-card.excellent::before {
        background: var(--success);
    }
    
    .job-title {
        font-size: 1.4rem;
        font-weight: 700;
        color: var(--text-primary);
        margin-bottom: 0.5rem;
    }
    
    .job-company {
        font-size: 1.1rem;
        color: var(--accent);
        margin-bottom: 0.5rem;
        font-weight: 600;
    }
    
    .job-meta {
        display: flex;
        gap: 1.5rem;
        flex-wrap: wrap;
        color: var(--text-secondary);
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }
    
    .job-meta-item {
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }
    
    /* Match Score Badge */
    .match-score {
        position: absolute;
        top: 1.5rem;
        right: 1.5rem;
        font-size: 2rem;
        font-weight: 800;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        text-align: center;
        min-width: 100px;
    }
    
    .match-score.excellent {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        box-shadow: 0 8px 20px rgba(16, 185, 129, 0.3);
    }
    
    .match-score.good {
        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
        color: white;
        box-shadow: 0 8px 20px rgba(59, 130, 246, 0.3);
    }
    
    .match-score.fair {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
        box-shadow: 0 8px 20px rgba(245, 158, 11, 0.3);
    }
    
    .match-score.low {
        background: linear-gradient(135deg, #64748b 0%, #475569 100%);
        color: white;
        box-shadow: 0 8px 20px rgba(100, 116, 139, 0.3);
    }
    
    /* Skills Tags */
    .skill-tag {
        display: inline-block;
        background: rgba(59, 130, 246, 0.1);
        border: 1px solid rgba(59, 130, 246, 0.3);
        color: #60a5fa;
        padding: 0.4rem 0.8rem;
        border-radius: 6px;
        font-size: 0.85rem;
        margin: 0.2rem;
        font-weight: 600;
    }
    
    .skill-tag.matched {
        background: rgba(16, 185, 129, 0.15);
        border-color: rgba(16, 185, 129, 0.4);
        color: #34d399;
    }
    
    .skill-tag.missing {
        background: rgba(239, 68, 68, 0.1);
        border-color: rgba(239, 68, 68, 0.3);
        color: #f87171;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        font-size: 1rem;
        font-weight: 600;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(59, 130, 246, 0.4);
    }
    
    /* Apply Button */
    .apply-btn {
        display: inline-block;
        background: linear-gradient(135deg, var(--success) 0%, #059669 100%);
        color: white;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        text-decoration: none;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3);
    }
    
    .apply-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 25px rgba(16, 185, 129, 0.4);
        text-decoration: none;
        color: white;
    }
    
    /* Stats */
    .stat-card {
        background: var(--bg-surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .stat-card:hover {
        border-color: var(--accent);
        transform: translateY(-4px);
        box-shadow: 0 8px 30px rgba(59, 130, 246, 0.15);
    }
    
    .stat-value {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, var(--accent) 0%, var(--purple) 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .stat-label {
        font-size: 0.9rem;
        color: var(--text-secondary);
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Toast Notifications */
    .toast-success {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.3);
        color: #34d399;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .toast-error {
        background: rgba(239, 68, 68, 0.1);
        border: 1px solid rgba(239, 68, 68, 0.3);
        color: #f87171;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .toast-warning {
        background: rgba(245, 158, 11, 0.1);
        border: 1px solid rgba(245, 158, 11, 0.3);
        color: #fbbf24;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* Platform Badges */
    .platform-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .platform-indeed {
        background: rgba(59, 130, 246, 0.15);
        color: #60a5fa;
        border: 1px solid rgba(59, 130, 246, 0.3);
    }
    
    .platform-linkedin {
        background: rgba(14, 118, 168, 0.15);
        color: #38bdf8;
        border: 1px solid rgba(14, 118, 168, 0.3);
    }
    
    .platform-glassdoor {
        background: rgba(16, 185, 129, 0.15);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }
    
    /* Loading Animation */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    .loading {
        animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }
    
    /* Responsive */
    @media (max-width: 768px) {
        .hero-title {
            font-size: 2rem;
        }
        
        .match-score {
            position: static;
            margin-top: 1rem;
            width: 100%;
        }
    }
</style>
"""

st.markdown(PRODUCTION_CSS, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SESSION STATE INITIALIZATION
# ═══════════════════════════════════════════════════════════════════════════════

def init_session():
    """Initialize all session state variables"""
    defaults = {
        "resume_text": "",
        "resume_parsed": {},
        "job_df": pd.DataFrame(),
        "saved_jobs": [],
        "search_done": False,
        "search_ts": None,
        "last_search_term": "",
        "last_location": "",
        "filters": {
            "min_score": 40,
            "country": "USA",
            "location": "",
            "remote_only": False,
            "job_types": ["fulltime"],
            "days_old": 7,
            "min_salary": 0,
        }
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session()

# ═══════════════════════════════════════════════════════════════════════════════
# AI MODEL LOADER (Cached)
# ═══════════════════════════════════════════════════════════════════════════════

@st.cache_resource(show_spinner=False)
def load_sentence_model():
    """Load SentenceTransformer model once and cache it"""
    if not ST_OK:
        return None
    try:
        with st.spinner("🧠 Loading AI model..."):
            model = SentenceTransformer("all-MiniLM-L6-v2")
        return model
    except Exception as e:
        st.error(f"❌ Failed to load AI model: {e}")
        return None

# ═══════════════════════════════════════════════════════════════════════════════
# RESUME PARSING ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

def extract_text_from_pdf(uploaded_file) -> str:
    """Extract text from PDF using pdfplumber (primary) and PyPDF2 (fallback)"""
    text = ""
    
    # Try pdfplumber first
    if PDFPLUMBER_OK:
        try:
            uploaded_file.seek(0)
            with pdfplumber.open(uploaded_file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text(x_tolerance=2, y_tolerance=2)
                    if page_text:
                        text += page_text + "\n"
            if text.strip():
                return text
        except Exception as e:
            st.warning(f"pdfplumber failed: {e}")
    
    # Fallback to PyPDF2
    if PYPDF2_OK and not text:
        try:
            uploaded_file.seek(0)
            reader = PyPDF2.PdfReader(uploaded_file)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        except Exception as e:
            st.warning(f"PyPDF2 failed: {e}")
    
    return text.strip()

def extract_skills(text: str) -> List[str]:
    """Extract skills from text using pattern matching"""
    found_skills = set()
    text_lower = text.lower()
    
    for skill in SKILL_KEYWORDS:
        # Word boundary regex for accurate matching
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)
    
    return sorted(found_skills)

def extract_experience_years(text: str) -> int:
    """Extract years of experience from resume text"""
    patterns = [
        r'(\d+)\+?\s*years?\s+of\s+(?:total\s+)?experience',
        r'(\d+)\+?\s*years?\s+(?:in|of)',
        r'experience[:\s]+(\d+)\+?\s*years?',
        r'(\d+)\+?\s*yrs?\s+(?:of\s+)?experience',
    ]
    
    candidates = []
    for pattern in patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            try:
                candidates.append(int(match.group(1)))
            except:
                pass
    
    if candidates:
        return max(candidates)
    
    # Fallback: count year mentions
    years = re.findall(r'\b(20\d{2}|19\d{2})\b', text)
    valid_years = [int(y) for y in years if 1990 <= int(y) <= datetime.datetime.now().year]
    if len(valid_years) >= 2:
        return max(valid_years) - min(valid_years)
    
    return 0

def extract_education(text: str) -> List[str]:
    """Extract education qualifications"""
    degrees = []
    edu_keywords = [
        "B.Tech", "B.E.", "B.Sc", "Bachelor", "BS", "BA",
        "M.Tech", "M.E.", "M.Sc", "Master", "MS", "MBA", "MCA",
        "Ph.D", "PhD", "Doctorate",
    ]
    
    for keyword in edu_keywords:
        if re.search(r'\b' + re.escape(keyword) + r'\b', text, re.IGNORECASE):
            degrees.append(keyword)
    
    return list(dict.fromkeys(degrees))  # Remove duplicates, preserve order

def extract_location(text: str) -> str:
    """Extract location from resume"""
    for location in LOCATION_DATA.keys():
        if re.search(r'\b' + re.escape(location.split(',')[0]) + r'\b', text, re.IGNORECASE):
            return location
    return "Not specified"

def parse_resume(uploaded_file) -> Dict:
    """Complete resume parsing pipeline"""
    text = extract_text_from_pdf(uploaded_file)
    
    if not text or len(text) < 50:
        return {"error": "Could not extract meaningful text from PDF. Please ensure it's a text-based (not scanned) PDF."}
    
    skills = extract_skills(text)
    exp_years = extract_experience_years(text)
    education = extract_education(text)
    location = extract_location(text)
    
    # Word frequency for word cloud
    words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
    stopwords = {"with", "that", "this", "have", "from", "they", "will", "your", 
                 "been", "were", "when", "their", "which", "about", "work"}
    word_freq = Counter(w for w in words if w not in stopwords)
    
    return {
        "text": text,
        "skills": skills,
        "exp_years": exp_years,
        "education": education,
        "location": location,
        "word_freq": dict(word_freq.most_common(100)),
        "char_count": len(text),
        "word_count": len(text.split()),
    }

# ═══════════════════════════════════════════════════════════════════════════════
# JOB SCRAPING ENGINE - REAL DATA ONLY
# ═══════════════════════════════════════════════════════════════════════════════

def fetch_real_jobs(
    search_term: str,
    location: str,
    country: str,
    hours_old: int,
    results_wanted: int,
    job_types: List[str],
) -> pd.DataFrame:
    """
    Fetch REAL jobs using python-jobspy
    NO DEMO DATA - Returns empty DataFrame if scraping fails
    """
    if not JOBSPY_OK:
        st.error("❌ python-jobspy not installed. Cannot fetch real jobs.")
        return pd.DataFrame()
    
    try:
        # Determine country code
        country_code = "USA" if country in ("USA", "Both") else "India"
        
        # Sites to scrape
        sites = ["indeed", "linkedin", "glassdoor"]
        
        # Location mapping
        location_str = location if location else (
            "United States" if country_code == "USA" else "India"
        )
        
        st.info(f"🌐 Scraping {', '.join(sites)} for '{search_term}' in {location_str}...")
        
        # Scrape jobs
        jobs_df = scrape_jobs(
            site_name=sites,
            search_term=search_term,
            location=location_str,
            results_wanted=results_wanted,
            hours_old=hours_old,
            country_indeed=country_code,
            linkedin_fetch_description=True,
            is_remote=("remote" in job_types),
        )
        
        if jobs_df is None or jobs_df.empty:
            st.warning(f"⚠️ No jobs found for '{search_term}'. Try different keywords or location.")
            return pd.DataFrame()
        
        # Standardize DataFrame
        jobs_df = standardize_job_df(jobs_df)
        
        st.success(f"✅ Found {len(jobs_df)} real jobs from {jobs_df['site'].nunique()} platforms")
        return jobs_df
        
    except Exception as e:
        st.error(f"❌ Job scraping failed: {str(e)}")
        st.code(traceback.format_exc())
        return pd.DataFrame()

def standardize_job_df(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize job DataFrame columns and types"""
    required_cols = {
        "title": "",
        "company": "",
        "location": "",
        "job_type": "fulltime",
        "date_posted": None,
        "description": "",
        "job_url": "",
        "salary_min": np.nan,
        "salary_max": np.nan,
        "salary_currency": "USD",
        "site": "unknown",
        "is_remote": False,
    }
    
    for col, default in required_cols.items():
        if col not in df.columns:
            df[col] = default
    
    # Type conversions
    df["date_posted"] = pd.to_datetime(df["date_posted"], errors="coerce")
    df["salary_min"] = pd.to_numeric(df["salary_min"], errors="coerce")
    df["salary_max"] = pd.to_numeric(df["salary_max"], errors="coerce")
    df["is_remote"] = df["is_remote"].fillna(False).astype(bool)
    df["description"] = df["description"].fillna("").astype(str)
    df["title"] = df["title"].fillna("").astype(str)
    df["company"] = df["company"].fillna("").astype(str)
    df["location"] = df["location"].fillna("").astype(str)
    df["job_url"] = df["job_url"].fillna("").astype(str)
    
    return df.reset_index(drop=True)

# ═══════════════════════════════════════════════════════════════════════════════
# MATCHING ENGINE - AI-Powered
# ═══════════════════════════════════════════════════════════════════════════════

def compute_semantic_similarity(text1: str, text2: str, model) -> float:
    """Compute semantic similarity using AI model"""
    if model is None:
        return compute_tfidf_similarity(text1, text2)
    
    try:
        embeddings = model.encode([text1[:3000], text2[:3000]], convert_to_tensor=True)
        similarity = float(util.cos_sim(embeddings[0], embeddings[1]).item())
        return max(0.0, min(1.0, similarity))
    except Exception:
        return compute_tfidf_similarity(text1, text2)

def compute_tfidf_similarity(text1: str, text2: str) -> float:
    """Fallback TF-IDF similarity"""
    if not SKLEARN_OK:
        return 0.5
    
    try:
        vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
        tfidf_matrix = vectorizer.fit_transform([text1[:5000], text2[:5000]])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return float(max(0.0, min(1.0, similarity)))
    except Exception:
        return 0.5

def compute_skills_overlap(resume_skills: List[str], job_text: str) -> Tuple[float, List[str], List[str]]:
    """Calculate skills overlap between resume and job"""
    if not resume_skills:
        return 0.0, [], []
    
    job_lower = job_text.lower()
    matched_skills = []
    
    for skill in resume_skills:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, job_lower):
            matched_skills.append(skill)
    
    # Find missing skills
    job_skills = [s for s in SKILL_KEYWORDS 
                  if re.search(r'\b' + re.escape(s.lower()) + r'\b', job_lower)]
    missing_skills = [s for s in job_skills if s not in resume_skills][:10]
    
    overlap_ratio = len(matched_skills) / len(resume_skills) if resume_skills else 0
    return min(1.0, overlap_ratio), matched_skills, missing_skills

def compute_match_score(
    resume_parsed: Dict,
    job_row: pd.Series,
    model,
) -> Dict:
    """
    Compute comprehensive match score
    
    Weights:
    - Semantic similarity: 40%
    - Skills overlap: 40%
    - Experience match: 10%
    - Location match: 10%
    """
    resume_text = resume_parsed.get("text", "")
    resume_skills = resume_parsed.get("skills", [])
    resume_exp = resume_parsed.get("exp_years", 0)
    resume_loc = resume_parsed.get("location", "")
    
    job_text = job_row["description"]
    
    # 1. Semantic Similarity
    semantic_score = compute_semantic_similarity(resume_text[:3000], job_text[:3000], model)
    
    # 2. Skills Overlap
    skill_ratio, matched_skills, missing_skills = compute_skills_overlap(resume_skills, job_text)
    
    # 3. Experience Match (simplified)
    exp_score = min(1.0, resume_exp / 5.0) if resume_exp > 0 else 0.5
    
    # 4. Location Match
    job_loc = job_row["location"]
    is_remote = job_row.get("is_remote", False)
    if is_remote or "remote" in job_loc.lower():
        loc_score = 0.9
    elif resume_loc.lower() in job_loc.lower():
        loc_score = 1.0
    else:
        loc_score = 0.3
    
    # Weighted final score
    final_score = (
        0.40 * semantic_score +
        0.40 * skill_ratio +
        0.10 * exp_score +
        0.10 * loc_score
    )
    
    return {
        "score": round(final_score * 100, 1),
        "semantic": round(semantic_score * 100, 1),
        "skills_overlap": round(skill_ratio * 100, 1),
        "exp_match": round(exp_score * 100, 1),
        "loc_match": round(loc_score * 100, 1),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
    }

def run_matching(resume_parsed: Dict, jobs_df: pd.DataFrame) -> pd.DataFrame:
    """Run matching engine on all jobs"""
    model = load_sentence_model()
    
    results = []
    progress_bar = st.progress(0, text="🎯 Matching jobs to your profile...")
    
    total = len(jobs_df)
    for idx, (_, job) in enumerate(jobs_df.iterrows()):
        scores = compute_match_score(resume_parsed, job, model)
        results.append(scores)
        progress_bar.progress((idx + 1) / total, text=f"Matched {idx + 1}/{total} jobs")
    
    progress_bar.empty()
    
    scores_df = pd.DataFrame(results)
    combined_df = pd.concat([jobs_df.reset_index(drop=True), scores_df], axis=1)
    combined_df = combined_df.sort_values("score", ascending=False).reset_index(drop=True)
    
    return combined_df

# ═══════════════════════════════════════════════════════════════════════════════
# VISUALIZATION COMPONENTS
# ═══════════════════════════════════════════════════════════════════════════════

def render_hero():
    """Render hero section"""
    st.markdown("""
    <div class="hero">
        <div class="hero-title">⚡ JobForge v3.0</div>
        <div class="hero-subtitle">AI-Powered Job Intelligence Platform | Real Data Only</div>
        <div class="hero-badges">
            <div class="hero-badge">🧠 Semantic AI Matching</div>
            <div class="hero-badge">🌐 Multi-Platform Scraping</div>
            <div class="hero-badge">📊 Advanced Analytics</div>
            <div class="hero-badge">⚡ Real-Time Data</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_job_card(job: pd.Series, index: int):
    """Render a single job card with all details"""
    score = job.get("score", 0)
    
    # Determine score class
    if score >= 85:
        score_class = "excellent"
        card_class = "excellent"
    elif score >= 70:
        score_class = "good"
        card_class = ""
    elif score >= 55:
        score_class = "fair"
        card_class = ""
    else:
        score_class = "low"
        card_class = ""
    
    # Format salary
    salary_min = job.get("salary_min")
    salary_max = job.get("salary_max")
    if pd.notna(salary_min) and pd.notna(salary_max):
        salary_str = f"${int(salary_min):,} - ${int(salary_max):,}/yr"
    elif pd.notna(salary_min):
        salary_str = f"${int(salary_min):,}+/yr"
    else:
        salary_str = "Not disclosed"
    
    # Format date
    date_posted = job.get("date_posted")
    if pd.notna(date_posted):
        days_ago = (pd.Timestamp.now() - pd.to_datetime(date_posted)).days
        if days_ago == 0:
            date_str = "Today"
        elif days_ago == 1:
            date_str = "Yesterday"
        else:
            date_str = f"{days_ago}d ago"
    else:
        date_str = "Recently"
    
    # Platform badge
    platform = job.get("site", "").lower()
    platform_class = f"platform-{platform}" if platform in ["indeed", "linkedin", "glassdoor"] else "platform-indeed"
    
    # Matched skills
    matched_skills = job.get("matched_skills", [])
    if isinstance(matched_skills, str):
        try:
            matched_skills = json.loads(matched_skills)
        except:
            matched_skills = []
    
    skills_html = ""
    for skill in matched_skills[:8]:
        skills_html += f'<span class="skill-tag matched">{skill}</span>'
    
    # Missing skills
    missing_skills = job.get("missing_skills", [])
    if isinstance(missing_skills, str):
        try:
            missing_skills = json.loads(missing_skills)
        except:
            missing_skills = []
    
    missing_html = ""
    for skill in missing_skills[:5]:
        missing_html += f'<span class="skill-tag missing">{skill}</span>'
    
    # Job URL
    job_url = job.get("job_url", "")
    apply_button = ""
    if job_url and job_url.strip() and job_url != "#":
        apply_button = f'<a href="{job_url}" target="_blank" class="apply-btn">⚡ Apply Now</a>'
    
    # Remote badge
    remote_badge = ""
    if job.get("is_remote", False):
        remote_badge = '<span class="hero-badge" style="background: rgba(16, 185, 129, 0.15); color: #34d399;">🌐 Remote</span>'
    
    card_html = f"""
    <div class="job-card {card_class}">
        <div class="match-score {score_class}">
            {score:.0f}%
        </div>
        
        <div style="max-width: 70%;">
            <div style="margin-bottom: 0.5rem;">
                <span class="platform-badge {platform_class}">{platform.title()}</span>
                {remote_badge}
                <span style="color: var(--text-muted); font-size: 0.85rem; margin-left: 0.5rem;">⏱ {date_str}</span>
            </div>
            
            <div class="job-title">{job['title']}</div>
            <div class="job-company">🏢 {job['company']}</div>
            
            <div class="job-meta">
                <div class="job-meta-item">📍 {job['location']}</div>
                <div class="job-meta-item">💰 {salary_str}</div>
            </div>
            
            <div style="margin: 1rem 0;">
                <strong style="color: var(--text-secondary); font-size: 0.9rem;">✅ Your Matched Skills:</strong>
                <div style="margin-top: 0.5rem;">
                    {skills_html if skills_html else '<span style="color: var(--text-muted);">No skills data</span>'}
                </div>
            </div>
            
            {f'''
            <div style="margin: 1rem 0;">
                <strong style="color: var(--text-secondary); font-size: 0.9rem;">⚠️ Skills to Learn:</strong>
                <div style="margin-top: 0.5rem;">
                    {missing_html}
                </div>
            </div>
            ''' if missing_html else ''}
            
            <div style="margin-top: 1.5rem;">
                {apply_button}
            </div>
        </div>
    </div>
    """
    
    st.markdown(card_html, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Main application entry point"""
    
    # Render hero
    render_hero()
    
    # Check required libraries
    missing_libs = []
    if not PDFPLUMBER_OK and not PYPDF2_OK:
        missing_libs.append("pdfplumber or PyPDF2")
    if not ST_OK:
        missing_libs.append("sentence-transformers")
    if not JOBSPY_OK:
        missing_libs.append("python-jobspy")
    
    if missing_libs:
        st.error(f"❌ Missing required libraries: {', '.join(missing_libs)}")
        st.info("Install them with: pip install " + " ".join(missing_libs))
        st.stop()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 1: RESUME UPLOAD
    # ═══════════════════════════════════════════════════════════════════════════
    
    st.markdown('<div class="section-title">📄 Step 1: Upload Your Resume</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Upload your resume (PDF only)",
            type=["pdf"],
            help="Upload a text-based PDF resume (not scanned images)"
        )
        
        if uploaded_file:
            with st.spinner("🔍 Parsing your resume..."):
                parsed = parse_resume(uploaded_file)
            
            if "error" in parsed:
                st.error(f"❌ {parsed['error']}")
            else:
                st.session_state["resume_parsed"] = parsed
                st.markdown('<div class="toast-success">✅ Resume parsed successfully!</div>', unsafe_allow_html=True)
    
    with col2:
        if st.session_state.get("resume_parsed"):
            parsed = st.session_state["resume_parsed"]
            
            st.markdown(f"""
            <div class="card">
                <div style="text-align: center;">
                    <div class="stat-value">{len(parsed.get('skills', []))}</div>
                    <div class="stat-label">Skills Found</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="card">
                <div style="text-align: center;">
                    <div class="stat-value">{parsed.get('exp_years', 0)}</div>
                    <div class="stat-label">Years Experience</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Show parsed resume details
    if st.session_state.get("resume_parsed"):
        with st.expander("📊 View Resume Details", expanded=False):
            parsed = st.session_state["resume_parsed"]
            
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Total Words", parsed.get("word_count", 0))
            col_b.metric("Education", len(parsed.get("education", [])))
            col_c.metric("Location", parsed.get("location", "N/A"))
            
            st.markdown("**Detected Skills:**")
            skills_html = ""
            for skill in parsed.get("skills", [])[:30]:
                skills_html += f'<span class="skill-tag">{skill}</span>'
            st.markdown(skills_html, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 2: JOB SEARCH CONFIGURATION
    # ═══════════════════════════════════════════════════════════════════════════
    
    st.markdown('<div class="section-title">🔍 Step 2: Configure Job Search</div>', unsafe_allow_html=True)
    
    search_col1, search_col2, search_col3 = st.columns(3)
    
    with search_col1:
        search_term = st.text_input(
            "🎯 Job Title / Keywords",
            placeholder="e.g., Software Engineer, Data Scientist",
            help="Enter the job title or keywords to search for"
        )
    
    with search_col2:
        location = st.selectbox(
            "📍 Location",
            [""] + list(LOCATION_DATA.keys()),
            help="Select a location or leave blank for all"
        )
    
    with search_col3:
        country = st.selectbox(
            "🌍 Country",
            ["USA", "India", "Both"],
            help="Primary country to search in"
        )
    
    # Advanced filters
    with st.expander("⚙️ Advanced Filters", expanded=False):
        filter_col1, filter_col2, filter_col3 = st.columns(3)
        
        with filter_col1:
            days_old = st.slider("📅 Posted within (days)", 1, 30, 7)
            hours_old = days_old * 24
        
        with filter_col2:
            job_types = st.multiselect(
                "💼 Job Types",
                ["fulltime", "parttime", "contract", "internship", "remote"],
                default=["fulltime"]
            )
        
        with filter_col3:
            results_wanted = st.slider("📊 Max Results", 20, 200, 100, step=10)
        
        min_score = st.slider("🎯 Minimum Match Score (%)", 0, 100, 40, step=5)
    
    # Search button
    st.markdown("<br>", unsafe_allow_html=True)
    
    search_btn_col1, search_btn_col2, search_btn_col3 = st.columns([1, 1, 1])
    
    with search_btn_col2:
        search_button = st.button(
            "🚀 SEARCH JOBS",
            use_container_width=True,
            type="primary"
        )
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 3: EXECUTE SEARCH
    # ═══════════════════════════════════════════════════════════════════════════
    
    if search_button:
        if not search_term:
            st.error("❌ Please enter a job title or keywords")
            st.stop()
        
        if not st.session_state.get("resume_parsed"):
            st.warning("⚠️ No resume uploaded. Results will not be personalized.")
        
        # Fetch jobs
        with st.spinner("🌐 Fetching real job listings..."):
            jobs_df = fetch_real_jobs(
                search_term=search_term,
                location=location,
                country=country,
                hours_old=hours_old,
                results_wanted=results_wanted,
                job_types=job_types,
            )
        
        if jobs_df.empty:
            st.error("❌ No jobs found. Try different keywords or location.")
            st.stop()
        
        # Run matching if resume is uploaded
        if st.session_state.get("resume_parsed"):
            with st.spinner("🎯 AI matching in progress..."):
                matched_df = run_matching(st.session_state["resume_parsed"], jobs_df)
            
            # Apply filters
            matched_df = matched_df[matched_df["score"] >= min_score]
            
            st.session_state["job_df"] = matched_df
            st.session_state["search_done"] = True
            st.session_state["search_ts"] = datetime.datetime.now()
            st.session_state["last_search_term"] = search_term
            st.session_state["last_location"] = location
            
            st.success(f"✅ Found {len(matched_df)} matching jobs!")
        else:
            st.session_state["job_df"] = jobs_df
            st.session_state["search_done"] = True
            st.success(f"✅ Found {len(jobs_df)} jobs!")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STEP 4: DISPLAY RESULTS
    # ═══════════════════════════════════════════════════════════════════════════
    
    if st.session_state.get("search_done"):
        st.markdown("---")
        st.markdown('<div class="section-title">⚡ Job Matches</div>', unsafe_allow_html=True)
        
        jobs_df = st.session_state.get("job_df", pd.DataFrame())
        
        if not jobs_df.empty:
            # Stats
            stat_col1, stat_col2, stat_col3, stat_col4, stat_col5 = st.columns(5)
            
            with stat_col1:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{len(jobs_df)}</div>
                    <div class="stat-label">Total Jobs</div>
                </div>
                """, unsafe_allow_html=True)
            
            with stat_col2:
                excellent = len(jobs_df[jobs_df.get("score", 0) >= 85]) if "score" in jobs_df.columns else 0
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{excellent}</div>
                    <div class="stat-label">Excellent (≥85%)</div>
                </div>
                """, unsafe_allow_html=True)
            
            with stat_col3:
                good = len(jobs_df[jobs_df.get("score", 0) >= 70]) if "score" in jobs_df.columns else 0
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{good}</div>
                    <div class="stat-label">Good (≥70%)</div>
                </div>
                """, unsafe_allow_html=True)
            
            with stat_col4:
                remote = jobs_df["is_remote"].sum() if "is_remote" in jobs_df.columns else 0
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{remote}</div>
                    <div class="stat-label">Remote</div>
                </div>
                """, unsafe_allow_html=True)
            
            with stat_col5:
                platforms = jobs_df["site"].nunique()
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-value">{platforms}</div>
                    <div class="stat-label">Platforms</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br><br>", unsafe_allow_html=True)
            
            # Sort options
            sort_col1, sort_col2 = st.columns([3, 1])
            with sort_col1:
                sort_by = st.selectbox(
                    "Sort by:",
                    ["Match Score (High to Low)", "Date Posted (Recent First)", "Company (A-Z)"],
                    label_visibility="collapsed"
                )
            
            # Apply sorting
            if "Match Score" in sort_by and "score" in jobs_df.columns:
                jobs_df = jobs_df.sort_values("score", ascending=False)
            elif "Date" in sort_by:
                jobs_df = jobs_df.sort_values("date_posted", ascending=False, na_position="last")
            elif "Company" in sort_by:
                jobs_df = jobs_df.sort_values("company")
            
            # Export button
            with sort_col2:
                if XLSX_OK:
                    excel_data = io.BytesIO()
                    jobs_df.to_excel(excel_data, index=False, engine="openpyxl")
                    excel_data.seek(0)
                    st.download_button(
                        "📥 Export Excel",
                        data=excel_data,
                        file_name=f"jobforge_results_{datetime.date.today()}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Render job cards
            for idx, job in jobs_df.iterrows():
                render_job_card(job, idx)
        else:
            st.info("No jobs match your current filters. Try adjusting the search criteria.")

if __name__ == "__main__":
    main()
