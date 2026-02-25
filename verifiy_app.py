import streamlit as st
import hashlib
import json
from web3 import Web3

st.set_page_config(page_title="Blockchain Certificate Verification", layout="centered")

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
.valid-text {
    color: green;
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

# ---------- HEADER ----------
st.markdown("<div class='title-text'>Blockchain Certificate Verification</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-text'>User Verification Interface</div>", unsafe_allow_html=True)

st.markdown("<div class='main-box'>", unsafe_allow_html=True)

st.subheader("Upload Certificate to Verify")

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# Load contract data
with open("contract_data.json") as f:
    contract_data = json.load(f)

contract = w3.eth.contract(
    address=contract_data["address"],
    abi=contract_data["abi"]
)

uploaded_file = st.file_uploader("Drag & Drop Certificate File Here or Click to Browse")

if uploaded_file is not None:
    file_bytes = uploaded_file.read()
    file_hash = hashlib.sha256(file_bytes).hexdigest()

    st.code(file_hash)

    if st.button("Verify Certificate"):
        is_valid = contract.functions.verifyCertificate(file_hash).call()

        if is_valid:
            st.markdown("<div class='valid-text'>✅ Certificate is VALID</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='invalid-text'>❌ Certificate is NOT VALID</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)
