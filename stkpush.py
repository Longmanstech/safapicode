from flask import Flask, request, jsonify
import requests
import base64
import datetime
import json

app = Flask(__name__)

CONSUMER_KEY = "oF8eDQWcJxwUSkgwwLKsbCrLwqoOGPeSMsF2Vd37PFRmnGIV"  # Replace with your Consumer Key
CONSUMER_SECRET = "PK20v3vUPjfyf54rdu765dxr43767YTXOx0gJC8tqCY6ZrWIVw2VAG0vJrWp"  # Replace with your Consumer Secret
BUSINESS_SHORT_CODE = "174379"
PASS_KEY = "bfb279f9aa9bdbcf158e97dd71a467cd2e0c893ugkghu7968ygf54dr72ada1ed2c919"
CALLBACK_URL = "https://your_domain/api/callback"

# Function to get access token
def get_access_token():
    url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    auth = f"{CONSUMER_KEY}:{CONSUMER_SECRET}"
    encoded_auth = base64.b64encode(auth.encode()).decode()

    headers = {
        "Authorization": f"Basic {encoded_auth}"
    }
    
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        return response.json().get("access_token")
    else:
        raise Exception(f"Error getting access token: {response.text}")

# Route for sample API
@app.route('/api/home', methods=['GET'])
def home():
    return jsonify({"message": "This is a sample API route."})

# Route to get access token
@app.route('/api/access_token', methods=['GET'])
def access_token():
    try:
        token = get_access_token()
        return jsonify({"message": f"😀 Your access token is {token}"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Route to handle STK Push
@app.route('/api/stkpush', methods=['POST'])
def stk_push():
    data = request.json
    phone_number = data.get("phone")
    account_number = data.get("accountNumber")
    amount = data.get("amount")

    if phone_number.startswith("0"):
        phone_number = "254" + phone_number[1:]

    try:
        access_token = get_access_token()
        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(
            f"{BUSINESS_SHORT_CODE}{PASS_KEY}{timestamp}".encode()
        ).decode()

        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        payload = {
            "BusinessShortCode": BUSINESS_SHORT_CODE,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": amount,
            "PartyA": phone_number,
            "PartyB": BUSINESS_SHORT_CODE,
            "PhoneNumber": phone_number,
            "CallBackURL": CALLBACK_URL,
            "AccountReference": account_number,
            "TransactionDesc": "Mpesa Daraja API stk push test",
        }

        response = requests.post(url, json=payload, headers=headers)

        if response.status_code == 200:
            return jsonify({
                "msg": "Request is successful. Please enter Mpesa PIN to complete the transaction.",
                "status": True,
                "response": response.json()
            })
        else:
            return jsonify({
                "msg": "Request failed.",
                "status": False,
                "error": response.text
            }), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Route for handling STK callback
@app.route('/api/callback', methods=['POST'])
def callback():
    try:
        data = request.json
        callback_data = data.get("Body", {}).get("stkCallback", {})
        merchant_request_id = callback_data.get("MerchantRequestID")
        checkout_request_id = callback_data.get("CheckoutRequestID")
        result_code = callback_data.get("ResultCode")
        result_desc = callback_data.get("ResultDesc")
        callback_metadata = callback_data.get("CallbackMetadata", {}).get("Item", [])

        print("STK PUSH CALLBACK:")
        print(f"MerchantRequestID: {merchant_request_id}")
        print(f"CheckoutRequestID: {checkout_request_id}")
        print(f"ResultCode: {result_code}")
        print(f"ResultDesc: {result_desc}")

        for item in callback_metadata:
            print(f"{item.get('Name')}: {item.get('Value')}")

        with open("stkcallback.json", "w") as file:
            json.dump(data, file, indent=4)

        return jsonify({"message": "Callback received successfully."})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
