import streamlit as st
import requests

API_URL = "https://online-fraud-detection-e5ku.onrender.com/"

st.set_page_config(
    page_title="UPI Fraud Detector",
    page_icon="🛡️",
    layout="wide",
)

# Custom styling
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.title {
    font-size: 34px;
    font-weight: 800;
    color: #17365d;
}
.subtitle {
    color: #64748b;
    font-size: 16px;
}
.result-card {
    padding: 22px;
    border-radius: 14px;
    background-color: #e8f5e9;
    text-align: center;
}
.fraud-card {
    padding: 22px;
    border-radius: 14px;
    background-color: #ffebee;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)


# Header
st.markdown(
    '<div class="title">🛡️ UPI Fraud Detector</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">AI-powered online payment fraud detection system</div>',
    unsafe_allow_html=True,
)

st.divider()

# Sidebar
st.sidebar.title("🛡️ Fraud Detection")
st.sidebar.info(
    "Enter transaction details to check whether "
    "a transaction is legitimate or potentially fraudulent."
)

st.sidebar.markdown("**Powered by Machine Learning**")


# Transaction form
st.subheader("💳 Transaction Details")

with st.form("fraud_form"):

    col1, col2 = st.columns(2)

    with col1:
        transaction_amount = st.number_input(
            "Transaction Amount (₹)",
            min_value=0.0,
            value=5000.0,
        )

        account_balance = st.number_input(
            "Account Balance (₹)",
            min_value=0.0,
            value=25000.0,
        )

        credit_score = st.number_input(
            "Credit Score",
            min_value=0,
            max_value=1000,
            value=700,
        )

        has_loan = st.selectbox(
            "Has Loan?",
            options=[0, 1],
            format_func=lambda x: "Yes" if x == 1 else "No",
        )

        emi_amount = st.number_input(
            "EMI Amount (₹)",
            min_value=0.0,
            value=0.0,
        )

        transaction_hour = st.slider(
            "Transaction Hour",
            min_value=0,
            max_value=23,
            value=12,
        )

        account_type = st.selectbox(
            "Account Type",
            [
                "Savings", "Current", "Salary",
                "NRI", "Fixed Deposit"
            ],
        )

        transaction_type = st.selectbox(
            "Transaction Type",
            [
                "UPI", "IMPS", "NEFT", "POS",
                "ATM_Withdrawal", "Net_Banking",
                "RTGS", "Auto_Debit", "Cheque",
                "Credit_Card"
            ],
        )

        transaction_direction = st.selectbox(
            "Transaction Direction",
            ["Debit", "Credit"],
        )

    with col2:
        merchant_category = st.selectbox(
            "Merchant Category",
            [
                "Retail", "Food & Dining", "E-Commerce",
                "Travel", "Salary", "Peer Transfer",
                "Utilities", "Healthcare", "Entertainment",
                "Government", "Investment", "Education",
                "Insurance", "Fuel", "Real Estate"
            ],
        )

        state = st.selectbox(
            "State",
            [
                "Maharashtra", "Karnataka", "Tamil Nadu",
                "Delhi", "Gujarat", "Telangana",
                "West Bengal", "Rajasthan", "UP", "Punjab"
            ],
        )

        loan_type = st.selectbox(
            "Loan Type",
            [
                None, "Personal", "Home", "Auto",
                "Business", "Education", "Gold"
            ],
            format_func=lambda x: "Not Applicable" if x is None else x,
        )

        transaction_status = st.selectbox(
            "Transaction Status",
            ["Success", "Failed", "Reversed", "Pending"],
        )

        channel = st.selectbox(
            "Transaction Channel",
            [
                "Mobile_App", "Web", "ATM",
                "POS_Terminal", "Branch", "API"
            ],
        )

        kyc_status = st.selectbox(
            "KYC Status",
            ["Verified", "Pending", "Expired"],
        )

    st.divider()

    submitted = st.form_submit_button(
        "🔍 Analyze Transaction",
        use_container_width=True,
    )


# Prediction
if submitted:

    data = {
        "transaction_amount": transaction_amount,
        "account_balance": account_balance,
        "credit_score": credit_score,
        "has_loan": has_loan,
        "emi_amount": emi_amount,
        "transaction_hour": transaction_hour,
        "account_type": account_type,
        "transaction_type": transaction_type,
        "transaction_direction": transaction_direction,
        "merchant_category": merchant_category,
        "state": state,
        "loan_type": loan_type,
        "transaction_status": transaction_status,
        "channel": channel,
        "kyc_status": kyc_status,
    }

    with st.spinner("Analyzing transaction..."):

        try:
            response = requests.post(
                API_URL,
                json=data,
                timeout=30,
            )

            response.raise_for_status()

            result = response.json()

            prediction = result["prediction"]
            probability = result["fraud_probability"]

            st.divider()
            st.subheader("📊 Analysis Result")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Transaction Amount",
                    f"₹{transaction_amount:,.2f}",
                )

            with col2:
                st.metric(
                    "Fraud Probability",
                    f"{probability * 100:.2f}%",
                )

            if prediction == "Fraudulent":

                st.markdown(
                    '<div class="fraud-card">'
                    '<h2>⚠️ FRAUDULENT TRANSACTION</h2>'
                    '<p>The model has classified this transaction as potentially fraudulent.</p>'
                    '</div>',
                    unsafe_allow_html=True,
                )

            else:

                st.markdown(
                    '<div class="result-card">'
                    '<h2>✅ LEGITIMATE TRANSACTION</h2>'
                    '<p>The model has classified this transaction as legitimate.</p>'
                    '</div>',
                    unsafe_allow_html=True,
                )

            st.write("### Fraud Probability")
            st.progress(float(probability))

            st.caption(
                "This is a machine learning prediction, "
                "not a confirmed bank fraud determination."
            )

        except requests.exceptions.ConnectionError:
            st.error(
                "Cannot connect to FastAPI. "
                "Please start the backend first."
            )

        except requests.exceptions.Timeout:
            st.error("API request timed out. Please try again.")

        except requests.exceptions.HTTPError as e:
            st.error(f"API error: {e.response.text}")

        except (ValueError, KeyError):
            st.error("Invalid response received from the API.")

        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")
