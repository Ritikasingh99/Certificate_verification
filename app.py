import streamlit as st
import hashlib
import json
from web3 import Web3

st.set_page_config(page_title="Blockchain Certificate Verification", layout="centered")

# ---------- ADMIN CONFIG ----------
ADMIN_USERNAME = "Ritika Singh"
ADMIN_PASSWORD_HASH = hashlib.sha256("Kanhaji@123".encode()).hexdigest()

# ---------- CONNECT BLOCKCHAIN ----------
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

with open("contract_data.json") as f:
    contract_data = json.load(f)

contract = w3.eth.contract(
    address=contract_data["address"],
    abi=contract_data["abi"]
)

private_key = "0x04c08e74ad5d193df975bc72a88ce5389127393abe3d9b095cfc13e1814480c4"
account = w3.eth.account.from_key(private_key)

# ---------- CUSTOM CSS ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(to right, #0f4c81, #1e81ce);
}
.main-box {
    background-color: white;
    padding: 40px;
    border-radius: 15px;
    box-shadow: 0px 8px 25px rgba(0,0,0,0.2);
    text-align: center;
}
.title-text {
    text-align: center;
    color: white;
    font-size: 38px;
    font-weight: bold;
}
.stButton>button {
    background-color: #1e81ce;
    color: white;
    font-size: 18px;
    padding: 10px 30px;
    border-radius: 8px;
    border: none;
}
.valid-text {
    color: #7FFF00;
    font-size: 22px;
    font-weight: bold;
}
.invalid-text {
    color: red;
    font-size: 22px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ---------- SESSION STATE ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------- HEADER ----------
st.markdown("<div class='title-text'>Blockchain Certificate Verification</div>", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
menu = st.sidebar.selectbox(
    "Navigation",
    ["Home", "Admin Authorization", "Certificate Verification"]
)

# ================= HOME =================
if menu == "Home":
    st.markdown("<div class='main-box'>", unsafe_allow_html=True)
    st.subheader("Welcome to Blockchain Certificate Verification System")
    st.write("• Admin can issue certificates")
    st.write("• Users can verify certificates")
    st.write("• Certificates are stored securely on Blockchain")
    st.markdown("</div>", unsafe_allow_html=True)

# ================= ADMIN PANEL =================
elif menu == "Admin Authorization":

    if not st.session_state.logged_in:
        st.markdown("<div class='main-box'>", unsafe_allow_html=True)
        st.subheader("Admin Login")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            password_hash = hashlib.sha256(password.encode()).hexdigest()

            if username == ADMIN_USERNAME and password_hash == ADMIN_PASSWORD_HASH:
                st.session_state.logged_in = True
                st.success("Login Successful ✅")
                st.rerun()
            else:
                st.error("Invalid Credentials ❌")

        st.markdown("</div>", unsafe_allow_html=True)

    else:
        st.markdown("<div class='main-box'>", unsafe_allow_html=True)
        st.subheader("Upload Certificate to Issue")

        uploaded_file = st.file_uploader("Drag & Drop Certificate or Click to Browse")

        if uploaded_file:
            file_bytes = uploaded_file.read()
            file_hash = hashlib.sha256(file_bytes).hexdigest()
            st.code(file_hash)

            if st.button("Issue Certificate"):
                nonce = w3.eth.get_transaction_count(account.address)

                transaction = contract.functions.issueCertificate(file_hash).build_transaction({
                    "chainId": 1337,
                    "gas": 2000000,
                    "gasPrice": w3.to_wei("20", "gwei"),
                    "nonce": nonce,
                })

                signed_tx = w3.eth.account.sign_transaction(transaction, private_key)
                tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
                w3.eth.wait_for_transaction_receipt(tx_hash)

                st.success("Certificate Issued Successfully ✅")

        st.markdown("</div>", unsafe_allow_html=True)

        st.subheader("All Issued Certificates")
        certificates = contract.functions.getAllCertificates().call()
        for cert in certificates:
            st.write(cert)

        if st.button("Logout"):
            st.session_state.logged_in = False
            st.rerun()

# ================= VERIFICATION PANEL =================
elif menu == "Certificate Verification":

    st.markdown("<div class='main-box'>", unsafe_allow_html=True)
    st.subheader("Upload Certificate to Verify")

    uploaded_file = st.file_uploader("Drag & Drop Certificate or Click to Browse")

    if uploaded_file:
        file_bytes = uploaded_file.read()
        file_hash = hashlib.sha256(file_bytes).hexdigest()
        #st.code(file_hash)

        if st.button("Verify Certificate"):
            is_valid = contract.functions.verifyCertificate(file_hash).call()

            if is_valid:
                st.markdown("<div class='valid-text'>✅ Certificate is VALID</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div class='invalid-text'>❌ Certificate is NOT VALID</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)
