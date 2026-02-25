from solcx import compile_standard
from web3 import Web3
import json

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

private_key = "0x04c08e74ad5d193df975bc72a88ce5389127393abe3d9b095cfc13e1814480c4"
account = w3.eth.account.from_key(private_key)

# Read Solidity file
with open("certificate.sol", "r") as file:
    contract_source_code = file.read()

# Compile contract
compiled_sol = compile_standard({
    "language": "Solidity",
    "sources": {
        "certificate.sol": {
            "content": contract_source_code
        }
    },
    "settings": {
        "outputSelection": {
            "*": {
                "*": ["abi", "evm.bytecode"]
            }
        }
    }
}, solc_version="0.8.0")

abi = compiled_sol['contracts']['certificate.sol']['CertificateVerification']['abi']
bytecode = compiled_sol['contracts']['certificate.sol']['CertificateVerification']['evm']['bytecode']['object']

# Deploy contract
Certificate = w3.eth.contract(abi=abi, bytecode=bytecode)

nonce = w3.eth.get_transaction_count(account.address)

transaction = Certificate.constructor().build_transaction({
    "chainId": 1337,
    "gas": 2000000,
    "gasPrice": w3.to_wei("20", "gwei"),
    "nonce": nonce,
})

signed_tx = w3.eth.account.sign_transaction(transaction, private_key)
tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)

tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

print("Contract deployed at:", tx_receipt.contractAddress)

# Save contract data
with open("contract_data.json", "w") as f:
    json.dump({
        "abi": abi,
        "address": tx_receipt.contractAddress
    }, f)
