import streamlit as st
import pandas as pd
import joblib
import time
from datetime import datetime, time as dt_time

# --- Page Configuration ---
st.set_page_config(
    page_title="Ride Price Prediction",
    page_icon="🚗",
    layout="wide",  # CHANGED: 'centered' to 'wide' for full screen
    initial_sidebar_state="collapsed"
)

# --- MODEL LOADING ---
@st.cache_resource
def load_model():
    try:
        model = joblib.load('model.pkl')
        return model
    except FileNotFoundError:
        st.error("Error: Model file 'model.pkl' not found.")
        return None
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None

model = load_model()

# --- PREDICTION FUNCTION ---
def get_prediction(passenger_count, ride_date, ride_time, distance_km):
    if model is None: return None
    Hour = ride_time.hour
    day = ride_date.day
    Month = ride_date.month
    Weekday = ride_date.weekday()
    input_data = {
        'passenger_count': [passenger_count], 'Hour': [Hour], 'day': [day],
        'Month': [Month], 'Weekday': [Weekday], 'distance_km': [distance_km]
    }
    model_columns = ['passenger_count', 'Hour', 'day', 'Month', 'Weekday', 'distance_km']
    input_df = pd.DataFrame(input_data)[model_columns]
    try:
        prediction = model.predict(input_df)
        return prediction[0]
    except Exception as e:
        st.error(f"Prediction Error: {e}")
        return None

# --- HIGH-CONTRAST "PRO" UI (Same CSS, works on wide) ---
st.markdown("""
    <style>
    /* 1. Page Background */
    [data-testid="stAppViewContainer"] {
        background-color: #0a0a0a;
        color: #fafafa;
    }
    
    /* 2. Main Content Card */
    .main-container {
        background-color: #111111;
        border: 1px solid #333;
        border-radius: 12px;
        padding: 2.5rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
        /* Added margin-top for wide layout */
        margin-top: 1.5rem; 
    }

    /* 3. Title */
    h1 {
        color: #ffffff;
        font-weight: 700;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    
    /* 4. Input Widgets (BIGGER) */
    label, .stDateInput, .stTimeInput {
        color: #fafafa !important;
        font-size: 1.25rem !important;
        font-weight: 500;
    }
    
    .stNumberInput input, .stDateInput input, .stTimeInput input {
        background-color: #0a0a0a;
        color: #00ffff;
        border: 1px solid #444;
        border-radius: 8px;
        font-size: 1.25rem;
        padding: 10px;
    }
    
    .stSlider [data-testid="stThumb"] {
        background-color: #00ffff;
    }
    .stSlider [data-testid="stTrack"] {
        background-color: #333;
    }
    
    /* 5. Button (BIGGER) */
    .stButton > button {
        background-color: #00ffff;
        color: #000000;
        border: none;
        border-radius: 8px;
        padding: 14px 20px;
        font-weight: 700;
        font-size: 1.3rem;
        width: 100%;
        transition: all 0.2s ease-in-out;
    }
    .stButton > button:hover {
        background-color: #ffffff;
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.5);
    }
    
    /* 6. --- THE RESULT (BIGGER) --- */
    .result-container {
        text-align: center;
        padding: 2rem 1rem;
    }
    .result-label {
        font-size: 1.8rem;
        color: #888;
        font-weight: 500;
        margin-bottom: -10px;
    }
    .result-value {
        font-size: 6.5rem;
        color: #00ffff;
        font-weight: 800;
        line-height: 1.2;
    }
    .result-delta {
        font-size: 1.4rem;
        color: #aaa;
    }
    
    </style>
""", unsafe_allow_html=True)

# --- Session State to manage the flow ---
if 'price' not in st.session_state:
    st.session_state.price = None
if 'distance' not in st.session_state:
    st.session_state.distance = 10.0

# --- UI LOGIC ---

# CHANGED: New Title
st.title("🚗 Ride Price Prediction") 

# Use columns to add margins to the wide layout, so it doesn't stretch too much
col1, col2, col3 = st.columns([1, 8, 1]) # [Margin, Content, Margin]

with col2:
    st.markdown('<div class="main-container">', unsafe_allow_html=True)

    # --- STEP 1: Show Inputs ---
    if st.session_state.price is None:
        colA, colB = st.columns(2)
        with colA:
            distance_km = st.number_input(
                "Distance (km)", 
                min_value=0.1, max_value=200.0, value=10.0, step=0.1, key="dist_input"
            )
            ride_date = st.date_input(
                "Date",
                value=datetime.now().date(), key="date_input"
            )
            
        with colB:
            passenger_count = st.slider(
                "Passengers",
                min_value=1, max_value=6, value=1, key="pass_input"
            )
            ride_time = st.time_input(
                "Time",
                value=dt_time(10, 30), key="time_input"
            )
        
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Calculate Price"):
            if model is None:
                st.error("Model is not loaded.")
            else:
                with st.spinner("Calculating..."):
                    price = get_prediction(
                        passenger_count=st.session_state.pass_input,
                        ride_date=st.session_state.date_input,
                        ride_time=st.session_state.time_input,
                        distance_km=st.session_state.dist_input
                    )
                    if price is not None:
                        st.session_state.price = price
                        st.session_state.distance = st.session_state.dist_input
                        st.rerun()
                    else:
                        st.warning("Could not calculate price.")

    # --- STEP 2: Show Result ---
    else:
        st.markdown(f"""
            <div class="result-container">
                <p class="result-label">Estimated Fare</p>
                <p class="result-value">₹ {st.session_state.price:.2f}</p>
                <p class="result-delta">for {st.session_state.distance} km</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.balloons()
        
        if st.button("Calculate New Price"):
            st.session_state.price = None
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)