# pyrefly: ignore [missing-import]
import streamlit as st
import time
import json
# pyrefly: ignore [missing-import]
import google.generativeai as genai

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="The Multi-Agent IPL Match Strategist",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM CSS ---
st.markdown("""
    <style>
    /* Dark cricket-themed styling */
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    
    .stCard {
        background-color: #1E2329;
        border-radius: 10px;
        padding: 20px;
        border: 1px solid #333;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        margin-bottom: 1rem;
    }
    
    .stMetric {
        background-color: #1E2329;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #1E90FF;
    }
    
    .section-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #E2E8F0;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    .response-text {
        font-size: 1.05rem;
        line-height: 1.5;
        color: #CBD5E1;
    }
    
    /* Header styling */
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        text-align: center;
        background: linear-gradient(90deg, #1E90FF, #00FA9A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .sub-title {
        font-size: 1.2rem;
        text-align: center;
        color: #94A3B8;
        font-style: italic;
        margin-bottom: 2rem;
    }
    
    hr {
        border-color: #333;
    }
    </style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.header("🔑 API Setup")
    api_key = st.text_input("Gemini API Key", type="password", help="Get your API key from Google AI Studio")
    if api_key:
        genai.configure(api_key=api_key)
    st.markdown("---")
    st.markdown("This app uses Google Gemini to dynamically generate multi-agent tactical analysis based on match context.")

# --- HEADER ---
st.markdown('<div class="main-title">🏏The Multi-Agent IPL Match Strategist</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">"AI-powered IPL tactical captain using Google Gemini"</div>', unsafe_allow_html=True)
st.divider()

# --- LAYOUT ---
col_inputs, col_outputs = st.columns([1, 2], gap="large")

with col_inputs:
    st.subheader("📊 Match Context")
    
    # Input rows
    teams = ["CSK", "MI", "KKR", "PBKS", "SRH"]
    c1, c2 = st.columns(2)
    with c1:
        batting_team = st.selectbox("Batting Team", teams, index=1)
    with c2:
        bowling_teams = [t for t in teams if t != batting_team]
        bowling_team = st.selectbox("Bowling Team", bowling_teams, index=0)
        
    c3, c4 = st.columns(2)
    with c3:
        score = st.text_input("Current Score", value="154/4")
    with c4:
        overs = st.text_input("Overs", value="16.2")
        
    # Auto-calculate balls left and wickets left (T20 format)
    try:
        wickets_fallen = int(score.split('/')[1])
        default_wickets = str(10 - wickets_fallen)
    except:
        default_wickets = "6"

    try:
        over_parts = overs.split('.')
        completed_overs = int(over_parts[0])
        extra_balls = int(over_parts[1]) if len(over_parts) > 1 else 0
        total_balls_bowled = completed_overs * 6 + extra_balls
        default_balls = str(120 - total_balls_bowled)
    except:
        default_balls = "18"
        
    c5, c6, c7 = st.columns(3)
    with c5:
        runs_needed = st.text_input("Runs Needed", value="36")
    with c6:
        balls_left = st.text_input("Balls Left", value=default_balls, disabled=True)
    with c7:
        wickets_left = st.text_input("Wickets Left", value=default_wickets, disabled=True)
        
    st.markdown("---")
    
    team_players = {
        "MI": ("Suryakumar Yadav", "Tim David"),
        "CSK": ("Ruturaj Gaikwad", "Shivam Dube"),
        "RCB": ("Virat Kohli", "Glenn Maxwell"),
        "KKR": ("Shreyas Iyer", "Andre Russell"),
        "RR": ("Sanju Samson", "Jos Buttler"),
        "SRH": ("Heinrich Klaasen", "Travis Head"),
        "DC": ("Rishabh Pant", "Tristan Stubbs"),
        "PBKS": ("Shikhar Dhawan", "Liam Livingstone"),
        "GT": ("Shubman Gill", "Rashid Khan"),
        "LSG": ("KL Rahul", "Nicholas Pooran")
    }
    
    default_strikers = list(team_players.get(batting_team.strip().upper(), ("Player 1", "Player 2")))

    c8, c9 = st.columns(2)
    with c8:
        striker = st.selectbox("Striker", default_strikers, index=0)
    with c9:
        non_striker_options = [p for p in default_strikers if p != striker]
        non_striker = st.selectbox("Non-Striker", non_striker_options if non_striker_options else default_strikers, index=0)
        
    try:
        r_needed = int(runs_needed)
        b_left = int(balls_left)
        rrr = (r_needed / b_left) * 6 if b_left > 0 else 0
        st.metric("Required Run Rate (RRR)", f"{rrr:.2f}")
    except ValueError:
        st.metric("Required Run Rate (RRR)", "N/A")
    st.markdown("---")
    
    # Dropdowns
    pitch_type = st.selectbox("Pitch Type", ["flat", "turning", "two-paced"], index=1)
    dew_factor = st.selectbox("Dew Factor", ["yes", "no"], index=0)
    captain_personality = st.selectbox("Captain Personality", ["Dhoni", "Rohit", "Hardik"], index=0)
    
    st.markdown("<br>", unsafe_allow_html=True)
    generate_btn = st.button("🚀 Generate Tactical Decision", type="primary", use_container_width=True)

with col_outputs:
    st.subheader("📡 Tactical Analysis")
    
    if not generate_btn:
        st.info("👈 Enter match details and click **Generate Tactical Decision** to see the multi-agent debate and final strategy.")
    else:
        if not api_key:
            st.warning("⚠️ Please enter your Gemini API Key in the sidebar first!")
        else:
            with st.spinner("Agents are analyzing the situation..."):
                # --- GEMINI PROMPT ---
                prompt = f"""
                You are simulating an IPL tactical dugout consisting of multiple AI agents analyzing the following match situation:
                - Batting Team: {batting_team}
                - Bowling Team: {bowling_team}
                - Score: {score} in {overs} overs
                - Target/Runs Needed: {runs_needed} from {balls_left} balls (Wickets left: {wickets_left})
                - Batters at Crease: {striker} (Striker) & {non_striker} (Non-Striker)
                - Pitch: {pitch_type}
                - Dew Factor: {dew_factor}
                - Captain Personality for Final Decision: {captain_personality}
                
                Generate a short, tactical, and realistic response in JSON format. The JSON must contain exactly these keys:
                "win_probability": (A percentage string representing the bowling team's chance, e.g. "62%")
                "win_prob_float": (A float between 0.0 and 1.0 representing the bowling team's chance)
                "strategist": (1-2 sentences of tactical advice from the Core Strategist, focusing on bowling/fielding changes)
                "advocate": (1-2 sentences from the Devil's Advocate countering the strategist's idea)
                "decision": (1-2 sentences from the Captain, reflecting the selected {captain_personality} personality, making the final call)
                
                Respond ONLY with valid JSON. Do not include markdown formatting like ```json.
                """
                
                try:
                    # Using Gemini 2.5 Flash for fast response
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    response = model.generate_content(prompt)
                    
                    # Clean the response text to parse JSON safely
                    response_text = response.text.strip()
                    if response_text.startswith("```json"):
                        response_text = response_text[7:]
                    if response_text.endswith("```"):
                        response_text = response_text[:-3]
                        
                    data = json.loads(response_text)
                    
                    # 1. WIN PROBABILITY
                    with st.container():
                        st.markdown('<div class="stCard">', unsafe_allow_html=True)
                        st.markdown('<div class="section-title">📈 Win Probability</div>', unsafe_allow_html=True)
                        st.metric(label="", value=data.get("win_probability", "50%"), delta="Advantage Bowling Team", label_visibility="collapsed")
                        st.progress(float(data.get("win_prob_float", 0.5)))
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                    time.sleep(0.5)
                        
                    # 2. STRATEGIST AGENT
                    with st.container():
                        st.markdown('<div class="stCard">', unsafe_allow_html=True)
                        st.markdown('<div class="section-title">🧠 Core Strategist</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="response-text">"{data.get("strategist", "No response")}"</div>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                    time.sleep(0.5)
                        
                    # 3. DEVIL'S ADVOCATE
                    with st.container():
                        st.markdown("""<div class="stCard" style="border-left: 4px solid #F87171;">""", unsafe_allow_html=True)
                        st.markdown("""<div class="section-title">😈 Devil's Advocate</div>""", unsafe_allow_html=True)
                        st.markdown(f'<div class="response-text">"{data.get("advocate", "No response")}"</div>', unsafe_allow_html=True)
                        st.markdown("""</div>""", unsafe_allow_html=True)
                        
                    time.sleep(0.5)
                    
                    # 4. FINAL CAPTAIN DECISION
                    with st.container():
                        st.markdown("""<div class="stCard" style="border-left: 4px solid #34D399; background-color: #1A2E25;">""", unsafe_allow_html=True)
                        st.markdown(f"""<div class="section-title">👨‍✈️ Final Decision ({captain_personality} Mode)</div>""", unsafe_allow_html=True)
                        st.markdown(f'<div class="response-text">"{data.get("decision", "No response")}"</div>', unsafe_allow_html=True)
                        st.markdown("""</div>""", unsafe_allow_html=True)
                        
                except Exception as e:
                    st.error(f"Error calling Gemini API: {str(e)}")
