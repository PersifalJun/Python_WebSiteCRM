from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import re
import requests
from decimal import Decimal, InvalidOperation
from config import JAVA_API_BASE, JAVA_API_TIMEOUT, JAVA_API_ENDPOINTS

app = Flask(__name__)
CORS(app)

PHONE_RX = re.compile(r"\d+")
API_KEY = os.getenv("LEAD_API_KEY", "changeme")


def normalize_phone(raw: str) -> str:
    digits = "".join(PHONE_RX.findall(raw or ""))
    if not digits:
        return ""
    if raw.strip().startswith("00"):
        return "+" + digits[2:]
    return "+" + digits if raw.strip().startswith("+") else digits


def parse_one_line(line: str) -> dict:
    parts = [p.strip() for p in (line or "").split(",")]
    if len(parts) != 6:
        raise ValueError("Ожидаю 6 полей: fio, phone, district, source, quantity, amount")
    fio, phone, district, source, quantity, amount = parts

    phone_n = normalize_phone(phone)
    if not phone_n:
        raise ValueError("Телефон пустой или в неверном формате")

    try:
        qty = int(quantity)
        if qty < 0:
            raise ValueError
    except Exception:
        raise ValueError("quantity должно быть целым числом ≥ 0")

    try:
        amt = Decimal(amount.replace(" ", "").replace(",", "."))
        if amt < 0:
            raise ValueError
        amt = amt.quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        raise ValueError("amount должно быть числом ≥ 0 (до 2 знаков после запятой)")

    return {
        "fio": fio,
        "phone": phone_n,
        "district": district,
        "source": source,
        "quantity": qty,
        "amount": str(amt),
    }


def crm_create_lead(payload: dict) -> requests.Response:
    url = f"{JAVA_API_BASE}{JAVA_API_ENDPOINTS['create_lead']}"
    headers = {"X-Api-Key": API_KEY}
    return requests.post(url, json=payload, headers=headers, timeout=JAVA_API_TIMEOUT)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/submit")
def submit():
    try:
        data = request.get_json(silent=True) or {}
        line = (data.get("line") or "").strip()
        if not line:
            return jsonify({"ok": False, "error": "Введите строку с данными"}), 400

        lead = parse_one_line(line)

        try:
            resp = crm_create_lead(lead)
        except requests.RequestException as e:
            return jsonify({"ok": False, "error": f"CRM недоступна: {e}"}), 502

        if resp.status_code in (200, 201):
            return jsonify({"ok": True, "message": "Заявка отправлена", "lead": lead})

        if resp.status_code == 401:
            return jsonify({"ok": False, "error": "Неверный X-Api-Key"}), 401

        if resp.status_code == 409:
            return jsonify({
                "ok": False,
                "alreadyExists": True,
                "message": "Заявка с таким телефоном уже существует"
            }), 409

        try:
            detail = resp.json()
        except Exception:
            detail = resp.text
        return jsonify({
            "ok": False,
            "error": "Ошибка от CRM",
            "status": resp.status_code,
            "detail": detail,
        }), 502

    except ValueError as ve:
        return jsonify({"ok": False, "error": str(ve)}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": f"Непредвиденная ошибка: {e}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
