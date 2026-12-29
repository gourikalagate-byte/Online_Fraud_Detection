
import os
import requests
import streamlit as st

<<<<<<< HEAD
# API URL from environment variable
API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")
=======
API_URL = "https://online-fraud-detection-e5ku.onrender.com/"
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488

# Page configuration
st.set_page_config(
    page_title="UPI Fraud Detection",
    page_icon="💳",
    layout="centered"
)

# Custom CSS
st.markdown("""
<style>
.stApp {
    background-color: #f4f7fc;
}

h1 {
    color: #174ea6;
    text-align: center;
}

.subtitle {
    text-align: center;
    color: gray;
}

.result-box {
    padding: 20px;
    border-radius: 12px;
    text-align: center;
    background: white;
}
</style>
""", unsafe_allow_html=True)


# Header
st.title("💳 UPI Fraud Detector")

st.markdown(
    '<p class="subtitle">Online Payment Fraud Detection System</p>',
    unsafe_allow_html=True
)

st.divider()


# Backend health check
try:
    health = requests.get(
        f"{API_URL}/health",
        timeout=5
    )

    if health.ok and health.json().get("model_loaded"):
        st.success("Backend Connected | Model Loaded")
    else:
        st.error("Backend is running, but model is not loaded.")

except requests.exceptions.RequestException:
    st.error("Cannot connect to FastAPI backend.")


st.divider()

st.subheader("Enter Transaction Details")


# Input form
with st.form("transaction_form"):

    amount = st.number_input(
        "Transaction Amount (₹)",
        min_value=0.0,
        value=100.0,
        step=100.0
    )

    sender_id = st.number_input(
        "Sender ID",
        min_value=0,
        value=2211,
        step=1
    )

    receiver_id = st.number_input(
        "Receiver ID",
        min_value=0,
        value=5795,
        step=1
    )

    hour = st.number_input(
        "Transaction Hour",
        min_value=0,
        max_value=23,
        value=12
    )

    location = st.selectbox(
        "Location",
        [
            "Delhi",
            "Mumbai",
            "Bangalore",
            "Chennai",
            "Kolkata",
            "Hyderabad",
            "Unknown",
            "Foreign"
        ]
    )

    merchant_category = st.selectbox(
        "Merchant Category",
        [
            "Travel",
            "Food",
            "Transfer",
            "Shopping",
            "Bills"
        ]
    )

    submitted = st.form_submit_button(
        "Predict Fraud",
        use_container_width=True
    )


# Prediction
if submitted:

    payload = {
        "amount": float(amount),
        "sender_id": int(sender_id),
        "receiver_id": int(receiver_id),
        "hour": int(hour),
        "location": location,
        "merchant_category": merchant_category
    }

    try:

        with st.spinner("Analyzing transaction..."):

            response = requests.post(
                f"{API_URL}/predict",
                json=payload,
                timeout=30
            )

            response.raise_for_status()

            result = response.json()

        prediction = result["prediction"]
        probability = float(result["fraud_probability"])

        st.divider()

        st.subheader("Prediction Result")

        # Display actual model output
        if prediction == 1:

            st.error("🚨 FRAUD TRANSACTION DETECTED")

        else:

            st.success("✅ TRANSACTION IS NOT FRAUD")

        # Probability
        st.metric(
            "Fraud Probability",
            f"{probability * 100:.2f}%"
        )

        st.progress(
            max(0.0, min(1.0, probability))
        )

        st.write(
            f"Model prediction: {prediction}"
        )

        # Input details
        with st.expander("Transaction Details"):

            st.json(payload)

        # Raw API response for debugging
        with st.expander("API Response"):

            st.json(result)

    except requests.exceptions.ConnectionError:

<<<<<<< HEAD
        st.error("FastAPI backend is not connected.")

    except requests.exceptions.Timeout:

        st.error("Request timed out.")

    except requests.exceptions.HTTPError as e:

        st.error(f"API Error: {e.response.text}")

    except Exception as e:

        st.error(f"Error: {str(e)}")


st.divider()

st.caption(
    "UPI Fraud Detection | Machine Learning Project"
)
=======
        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
