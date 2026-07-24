from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

TARGET_API = "https://sso-register-killersharmabot.vercel.app/send-email"

@app.route("/")
def home():
    return jsonify({
        "status": True,
        "author": "NguyenVanTai"
    })

@app.route("/send-email")
def send_email():
    email = request.args.get("email")

    if not email:
        return jsonify({
            "status": False,
            "message": "Thiếu email"
        }), 400

    try:
        requests.get(
            TARGET_API,
            params={"email": email},
            timeout=10
        )

        return jsonify({
            "status": True,
            "message": "Đã chặn thành công",
            "by": "NguyenVanTai"
        })

    except Exception as e:
        return jsonify({
            "status": False,
            "error": str(e)
        }), 500

app = app
