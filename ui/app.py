import os
import streamlit as st
import requests
import json
import re
from requests.exceptions import RequestException

# Page configurations
st.set_page_config(
    page_title="Domain Intel RAG",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling injection
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;700&display=swap');
    
    /* Font styles */
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif !important;
    }
    
    /* Custom Title block styling */
    .title-banner {
        background: linear-gradient(135deg, #161b22 0%, #0d1117 100%);
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    
    .title-banner h1 {
        background: linear-gradient(90deg, #58a6ff 0%, #bc8cf2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        margin: 0 !important;
        padding: 0 !important;
    }
    
    .title-banner p {
        color: #8b949e;
        font-size: 1rem;
        margin: 0.25rem 0 0 0 !important;
    }

    /* Subtitle and headings */
    .section-header {
        font-size: 1.3rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 1rem;
        border-bottom: 2px solid #30363d;
        padding-bottom: 0.5rem;
    }

    /* Card styling */
    .data-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        transition: all 0.2s ease-in-out;
    }
    
    .data-card:hover {
        transform: translateY(-2px);
        border-color: #58a6ff;
        box-shadow: 0 4px 20px rgba(88, 166, 255, 0.15);
    }
    
    .data-card-title {
        font-size: 0.8rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #58a6ff;
        margin-bottom: 0.5rem;
    }
    
    .data-card-value {
        font-size: 1rem;
        font-weight: 400;
        color: #f0f6fc;
        line-height: 1.4;
    }
    
    /* Email tag styling */
    .email-tag {
        display: inline-block;
        background-color: rgba(88, 166, 255, 0.1);
        color: #58a6ff;
        border: 1px solid rgba(88, 166, 255, 0.2);
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 0.85rem;
        margin: 3px;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .bullet-item {
        font-size: 0.95rem;
        color: #c9d1d9;
        margin-bottom: 5px;
        padding-left: 10px;
        border-left: 2px solid #bc8cf2;
    }

    /* Placeholder style */
    .placeholder-card {
        background-color: #161b22;
        border: 1px dashed #30363d;
        border-radius: 12px;
        padding: 4rem 2rem;
        text-align: center;
        color: #8b949e;
        margin-top: 1.5rem;
    }

    /* Status dot styles */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: #21262d;
        border: 1px solid #30363d;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    .status-dot {
        height: 8px;
        width: 8px;
        background-color: #238636;
        border-radius: 50%;
        display: inline-block;
    }
    .status-dot.offline {
        background-color: #da3633;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar Configurations
st.sidebar.markdown("### 🛠️ API & Connection Settings")
backend_url = st.sidebar.text_input("Analysis API URL", value=os.getenv("API_URL", "http://localhost:8000"))

# Check API status
api_online = False
try:
    res = requests.get(backend_url, timeout=2)
    if res.status_code == 200:
        api_online = True
except Exception:
    pass

st.sidebar.markdown("##### 📡 Connection Status")
if api_online:
    st.sidebar.markdown("""
        <div class="status-badge">
            <span class="status-dot"></span> <span style="color: #3fb950;">Connected</span>
        </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown("""
        <div class="status-badge">
            <span class="status-dot offline"></span> <span style="color: #f85149;">Offline</span>
        </div>
    """, unsafe_allow_html=True)

# Crawler Limits Configuration
st.sidebar.markdown("---")
st.sidebar.markdown("### 🕸️ Scraper Limits")
max_depth = st.sidebar.slider("Scrape Depth Level", min_value=1, max_value=3, value=2, 
                             help="1: main page only | 2: main page + sublinks | 3: deep crawl.")
max_pages = st.sidebar.number_input("Maximum Pages", min_value=1, max_value=50, value=15, step=1,
                                   help="Capping the total pages limits execution time.")

st.sidebar.markdown("---")
st.sidebar.info("🤖 **Engine Config**: Using Gemini 1.5 Flash via LangChain for high-speed analysis and token extraction.")

# Title Banner
st.markdown(f"""
<div class="title-banner">
    <div>
        <h1>Domain Intelligence RAG</h1>
        <p>Crawler-Extractor pipeline for automated target intelligence retrieval</p>
    </div>
    <div class="status-badge">
        <span class="status-dot {'offline' if not api_online else ''}"></span> 
        <span>API: {'Offline' if not api_online else 'Online'}</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Layout Setup: Inputs on Left, Results on Right
col_left, col_right = st.columns([1, 1.4], gap="large")

# Predefined Prompt Templates
templates = {
    "Custom Prompt": "",
    "📊 Company General Overview": "Summarize the company's core mission, list their executive team, and extract contact details.",
    "💡 Core Value Proposition": "Explain the core value proposition of this company in one sentence, and detail their main products/services.",
    "👥 Founder & Tech Stack Info": "Identify the founders of the company, and extract any details about the products they offer or technologies mentioned.",
    "📧 Contact Finder": "Extract all email addresses and contact information from the crawled pages."
}

with col_left:
    st.markdown('<div class="section-header">⚙️ Configuration & Inputs</div>', unsafe_allow_html=True)
    
    # Template selector (placed OUTSIDE the form so it is reactive and immediately updates the text area)
    template_choice = st.selectbox(
        "💡 Load Instructions Template",
        options=list(templates.keys())
    )
    instruction_text = templates[template_choice]
    
    # Form Container
    with st.form("analysis_input_form"):
        domain_input = st.text_input("🔗 Target Website Domain", value="https://example.com", help="Domain url to start crawling from.")
        
        target_datapoints = st.multiselect(
            "📋 Selected Datapoints",
            options=["Company Name", "Founders", "Emails", "Products", "Address", "Contact Numbers", "Technologies Used"],
            default=["Company Name", "Founders", "Emails", "Products"],
            help="Select the exact target fields the LLM should extract from the crawled context."
        )
        
        custom_instructions = st.text_area(
            "💬 Custom Queries & LLM Instructions",
            value=instruction_text,
            key=f"instructions_{template_choice}",
            placeholder="e.g. What is the core business structure? List any emails and contact names.",
            help="Provide additional extraction context or instructions for the Gemini LLM."
        )
        
        # Submit Button
        run_pipeline = st.form_submit_button("Launch Analysis Pipeline ⚡", use_container_width=True)

# Helper function to parse output JSON strings securely
def clean_and_parse_json(raw_result):
    if not raw_result:
        return None
        
    if isinstance(raw_result, dict) and "result" in raw_result:
        raw_result = raw_result["result"]
        
    if not isinstance(raw_result, str):
        return raw_result
        
    # Strip markdown codeblock wrappers if present
    raw_result = raw_result.strip()
    if raw_result.startswith("```"):
        first_newline = raw_result.find("\n")
        if first_newline != -1:
            raw_result = raw_result[first_newline:].strip()
        if raw_result.endswith("```"):
            raw_result = raw_result[:-3].strip()
            
    try:
        return json.loads(raw_result)
    except Exception:
        # Fallback regex search for bracketed structures
        match = re.search(r"(\{.*\}|\[.*\])", raw_result, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except Exception:
                pass
    return raw_result

with col_right:
    st.markdown('<div class="section-header">📊 Extraction Output</div>', unsafe_allow_html=True)
    
    # Track execution
    if run_pipeline:
        if not domain_input:
            st.warning("⚠️ Please provide a target domain URL to run the analysis.")
        else:
            # Prepare request parameters
            payload = {
                "domain": domain_input,
                "datapoints": target_datapoints,
                "query": custom_instructions if custom_instructions else "Extract the chosen target datapoints from the domain context.",
                "max_depth": max_depth,
                "max_pages": max_pages
            }
            
            # Use Streamlit status container for steps
            with st.status("Analyzing target domain...", expanded=True) as status:
                try:
                    status.write("🕷️ Scraping and parsing pages asynchronously...")
                    res = requests.post(f"{backend_url}/analyze", json=payload, timeout=65)
                    res.raise_for_status()
                    
                    status.write("📄 Processing HTML fragments, segmenting text nodes...")
                    response_json = res.json()
                    
                    status.write("🤖 Invoking Gemini Generative Model with context...")
                    success = response_json.get("success", True)
                    
                    if not success:
                        status.update(label="Analysis Failed!", state="error")
                        st.error(f"❌ Backend Error: {response_json.get('error', 'Scraping failed.')}")
                    else:
                        status.update(label="Analysis Completed!", state="complete", expanded=False)
                        
                        # Display Statistics
                        stats = response_json.get("stats", {})
                        st.markdown("### 📈 Pipeline Statistics")
                        m_col1, m_col2, m_col3 = st.columns(3)
                        m_col1.metric("Pages Indexed", stats.get("pages_crawled", 0))
                        m_col2.metric("Scraped Bytes", f"{stats.get('total_chars', 0):,} chars")
                        m_col3.metric("Response Status", "Optimal")
                        
                        # Tabs for cleaner visualization
                        tab_extracted, tab_urls, tab_debug = st.tabs([
                            "📊 Extracted Cards", 
                            "🔗 Crawled URLs", 
                            "🛠️ Debug Console"
                        ])
                        
                        with tab_extracted:
                            parsed_result = clean_and_parse_json(response_json)
                            
                            # Check generator level errors
                            if isinstance(parsed_result, dict) and "error" in parsed_result:
                                st.error(f"❌ LLM generation error: {parsed_result['error']}")
                            else:
                                if isinstance(parsed_result, dict):
                                    # Extract structured elements if present
                                    query_answer = parsed_result.get("query_answer")
                                    datapoints_dict = parsed_result.get("datapoints")
                                    
                                    # If the JSON follows our new structured format
                                    if query_answer is not None or datapoints_dict is not None:
                                        if query_answer:
                                            st.markdown("##### 💬 Custom Query Response")
                                            st.info(query_answer)
                                            st.markdown("---")
                                            
                                        if isinstance(datapoints_dict, dict):
                                            st.markdown("##### 📋 Extracted Target Datapoints")
                                            # Render datapoints as cards
                                            for key, val in datapoints_dict.items():
                                                st.markdown(f"""
                                                <div class="data-card">
                                                    <div class="data-card-title">{key}</div>
                                                    <div class="data-card-value">
                                                """, unsafe_allow_html=True)
                                                
                                                # Custom rendering for lists or email tags
                                                if isinstance(val, list):
                                                    if key.lower() == "emails":
                                                        email_html = "".join([f'<span class="email-tag">{item}</span>' for item in val])
                                                        st.markdown(f'<div>{email_html}</div>', unsafe_allow_html=True)
                                                    else:
                                                        list_html = "".join([f'<div class="bullet-item">{item}</div>' for item in val])
                                                        st.markdown(f'<div>{list_html}</div>', unsafe_allow_html=True)
                                                else:
                                                    st.markdown(f'{val}', unsafe_allow_html=True)
                                                    
                                                st.markdown("""
                                                    </div>
                                                </div>
                                                """, unsafe_allow_html=True)
                                    else:
                                        # Fallback to rendering flat dictionary as cards (backward compatibility)
                                        st.markdown("##### 🔍 Information Extractions")
                                        for key, val in parsed_result.items():
                                            st.markdown(f"""
                                            <div class="data-card">
                                                <div class="data-card-title">{key}</div>
                                                <div class="data-card-value">
                                            """, unsafe_allow_html=True)
                                            
                                            # Custom rendering for lists or email tags
                                            if isinstance(val, list):
                                                if key.lower() == "emails":
                                                    email_html = "".join([f'<span class="email-tag">{item}</span>' for item in val])
                                                    st.markdown(f'<div>{email_html}</div>', unsafe_allow_html=True)
                                                else:
                                                    list_html = "".join([f'<div class="bullet-item">{item}</div>' for item in val])
                                                    st.markdown(f'<div>{list_html}</div>', unsafe_allow_html=True)
                                            else:
                                                st.markdown(f'{val}', unsafe_allow_html=True)
                                                
                                            st.markdown("""
                                                </div>
                                            </div>
                                            """, unsafe_allow_html=True)
                                else:
                                    st.info("Raw LLM response (JSON formatting skipped):")
                                    st.code(str(parsed_result))
                                    
                        with tab_urls:
                            st.markdown("##### 🔗 Indexed URLs")
                            urls = stats.get("urls", [])
                            if urls:
                                for url in urls:
                                    st.markdown(f"- [{url}]({url})")
                            else:
                                st.write("No pages indexed.")
                                
                        with tab_debug:
                            st.markdown("##### 🛠️ Raw API Payload")
                            st.json(response_json)
                            
                except RequestException as e:
                    status.update(label="Connection Failure!", state="error")
                    st.error(
                        "❌ Failed to reach the FastAPI backend.\n\n"
                        f"Ensure your FastAPI server is online at **{backend_url}**.\n\n"
                        f"Error traceback: `{e}`"
                    )
    else:
        # Default Onboarding Placeholder
        st.markdown(f"""
        <div class="placeholder-card">
            <h3>⚡ Ready for Scrape Analysis</h3>
            <p style="margin-top: 10px;">Enter a domain URL and select target data points on the left pane, then click <b>Launch Analysis Pipeline</b> to begin crawling and extraction.</p>
        </div>
        """, unsafe_allow_html=True)
