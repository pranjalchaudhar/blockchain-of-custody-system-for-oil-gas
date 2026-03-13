from solcx import compile_standard, install_solc
from web3 import Web3
import json, os

# GANACHE CONNECTION CONFIG
ganache_url = "HTTP://127.0.0.1:7545"
my_address = "0xe5FF074C8a53AB1B23918967861368d6a4874F45"
private_key = "0xcaded728cd9e6b0babc0758dae25ba19e239152f9db5ae8ee1ffdbcff1d9a7f2"

# STEP 1: Install Solidity compiler
install_solc("0.8.0")

# STEP 2: Read updated Solidity source
contract_path = "../contracts/Custody.sol"

if not os.path.exists(contract_path):
    raise FileNotFoundError("❌ Custody.sol not found in contracts/ directory.")

with open(contract_path, "r") as file:
    contract_source = file.read()

# STEP 3: Compile contract
compiled_sol = compile_standard(
    {
        "language": "Solidity",
        "sources": {"Custody.sol": {"content": contract_source}},
        "settings": {
            "outputSelection": {"*": {"*": ["abi", "evm.bytecode"]}}
        },
    },
    solc_version="0.8.0",
)

# Save compiled data for reference
with open("compiled_code.json", "w") as file:
    json.dump(compiled_sol, file)

# Extract ABI and Bytecode
bytecode = compiled_sol["contracts"]["Custody.sol"]["CustodyChain"]["evm"]["bytecode"]["object"]
abi = compiled_sol["contracts"]["Custody.sol"]["CustodyChain"]["abi"]

# STEP 4: Connect to Ganache
w3 = Web3(Web3.HTTPProvider(ganache_url))
if not w3.is_connected():
    raise ConnectionError("❌ Unable to connect to Ganache. Make sure it’s running on port 7545.")

chain_id = 1337
print("✅ Connected to Ganache")

# STEP 5: Deploy updated CustodyChain contract
Custody = w3.eth.contract(abi=abi, bytecode=bytecode)
nonce = w3.eth.get_transaction_count(my_address)

transaction = Custody.constructor().build_transaction({
    "chainId": chain_id,
    "from": my_address,
    "nonce": nonce,
    "gasPrice": w3.to_wei("20", "gwei"),
})

signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)

print("⏳ Deploying CustodyChain contract to Ganache...")
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

print("✅ Contract deployed successfully!")
print("📜 Contract Address:", tx_receipt.contractAddress)

# STEP 6: Save ABI and Address
contract_data = {"abi": abi, "address": tx_receipt.contractAddress}
with open("contract_info.json", "w") as f:
    json.dump(contract_data, f)

print("✅ Contract info saved to backend/contract_info.json")
