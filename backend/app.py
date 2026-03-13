from flask import Flask, request, jsonify
from web3 import Web3
import json, hashlib, pandas as pd, os

app = Flask(__name__)


# Load contract info
with open("contract_info.json") as f:
    info = json.load(f)
abi = info["abi"]
address = info["address"]


# Connect to Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
account = "0xe5FF074C8a53AB1B23918967861368d6a4874F45"
private_key = "0xcaded728cd9e6b0babc0758dae25ba19e239152f9db5ae8ee1ffdbcff1d9a7f2"

contract = w3.eth.contract(address=address, abi=abi)
csv_file = "custody_records.csv"

# Helper: Store structured off-chain record
def store_offchain(data):
    columns = ["SampleID", "Location", "CollectedBy", "SampleType", "Quantity", 
               "Quality", "Date", "Time", "Notes", "Hash"]
    df = pd.DataFrame([data], columns=columns)
    if os.path.exists(csv_file):
        df.to_csv(csv_file, mode="a", header=False, index=False)
    else:
        df.to_csv(csv_file, index=False)


# Route: Add Record
@app.route("/add_record", methods=["POST"])
def add_record():
    try:
        data = request.json

        # Validate required fields
        required_fields = ["sample_id", "location", "collected_by"]
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": f"Missing required field: {field}"}), 400

        # Extract fields
        sample_id = data["sample_id"]
        location = data["location"]
        collected_by = data["collected_by"]
        sample_type = data.get("sample_type", "")
        quantity = str(data.get("quantity", ""))
        quality = data.get("quality", "")
        date = data.get("date", "")
        time = data.get("time", "")
        notes = data.get("notes", "")

        # Combine into a record string for hashing
        record_string = f"{sample_id}|{location}|{collected_by}|{sample_type}|{quantity}|{quality}|{date}|{time}|{notes}"
        record_hash = hashlib.sha256(record_string.encode()).hexdigest()

        # Build and send transaction
        nonce = w3.eth.get_transaction_count(account)
        txn = contract.functions.addRecord(
            sample_id, location, collected_by, sample_type, quantity, quality, record_hash
        ).build_transaction({
            "from": account,
            "nonce": nonce,
            "gas": 3000000,
            "gasPrice": w3.to_wei("20", "gwei"),
        })

        signed_txn = w3.eth.account.sign_transaction(txn, private_key=private_key)
        tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
        w3.eth.wait_for_transaction_receipt(tx_hash)

        # Store off-chain
        store_offchain({
            "SampleID": sample_id,
            "Location": location,
            "CollectedBy": collected_by,
            "SampleType": sample_type,
            "Quantity": quantity,
            "Quality": quality,
            "Date": date,
            "Time": time,
            "Notes": notes,
            "Hash": record_hash,
        })

        return jsonify({
            "message": "✅ Record added successfully!",
            "tx_hash": tx_hash.hex(),
            "record_hash": record_hash
        }), 200

    except Exception as e:
        print("❌ Error while adding record:", e)
        return jsonify({"error": str(e)}), 500


# Route: Verify Record
@app.route("/verify_record", methods=["POST"])
def verify_record():
    try:
        data = request.json
        sample_id = data.get("sample_id")

        if not sample_id:
            return jsonify({"error": "Sample ID is required"}), 400

        # Recreate hash from provided record details
        record_string = f"{sample_id}|{data.get('location', '')}|{data.get('collected_by', '')}|{data.get('sample_type', '')}|{data.get('quantity', '')}|{data.get('quality', '')}|{data.get('date', '')}|{data.get('time', '')}|{data.get('notes', '')}"
        record_hash = hashlib.sha256(record_string.encode()).hexdigest()

        verified = contract.functions.verifyRecord(sample_id, record_hash).call()
        return jsonify({
            "verified": verified,
            "computed_hash": record_hash
        }), 200

    except Exception as e:
        print("❌ Verification error:", e)
        return jsonify({"error": str(e)}), 500


# Route: Get All Records
@app.route("/get_records", methods=["GET"])
def get_records():
    try:
        if os.path.exists(csv_file):
            df = pd.read_csv(csv_file)
            return df.to_json(orient="records")
        return jsonify([])
    except Exception as e:
        print("❌ Error loading records:", e)
        return jsonify({"error": str(e)}), 500


# Run Flask Server
if __name__ == "__main__":
    app.run(debug=True)
