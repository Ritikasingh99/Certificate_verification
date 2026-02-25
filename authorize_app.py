import streamlit as st
import hashlib
import json
from web3 import Web3

st.set_page_config(page_title="Blockchain Certificate Verification", layout="centered")

# ---------- CONFIG ----------
ADMIN_USERNAME = "Ritika Singh"
ADMIN_PASSWORD_HASH = hashlib.sha256("Kanha@123".encode()).hexdigest()
# Change "admin123" to your own password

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
    font-size: 40px;
    font-weight: bold;
}

.sub-text {
    text-align: center;
    color: white;
    font-size: 20px;
    margin-bottom: 40px;
}

.stButton>button {
    background-color: #1e81ce;
    color: white;
    font-size: 18px;
    padding: 10px 30px;
    border-radius: 8px;
    border: none;
}
</style>
""", unsafe_allow_html=True)

# ---------- SESSION STATE ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------- HEADER ----------
st.markdown("<div class='title-text'>Blockchain Certificate Verification</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-text'>Authorization Interface</div>", unsafe_allow_html=True)

# ---------- LOGIN SCREEN ----------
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
            st.error("Invalid Username or Password ❌")

    st.markdown("</div>", unsafe_allow_html=True)

# ---------- AUTHORIZATION PANEL ----------
else:
    st.markdown("<div class='main-box'>", unsafe_allow_html=True)

    st.subheader("Upload Certificate to Issue")

    # Connect to Ganache
    w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

    # Load contract data
    with open("contract_data.json") as f:
        contract_data = json.load(f)

    contract = w3.eth.contract(
        address=contract_data["address"],
        abi=contract_data["abi"]
    )

    private_key = "0x04c08e74ad5d193df975bc72a88ce5389127393abe3d9b095cfc13e1814480c4"
    account = w3.eth.account.from_key(private_key)

    uploaded_file = st.file_uploader("Drag & Drop Certificate File Here or Click to Browse")

    if uploaded_file is not None:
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

            st.success("Certificate Successfully Issued on Blockchain ✅")

    st.markdown("</div>", unsafe_allow_html=True)

    # Show all issued certificates
    st.subheader("All Issued Certificates")

    certificates = contract.functions.getAllCertificates().call()

    for cert in certificates:
        st.write(cert)

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()
