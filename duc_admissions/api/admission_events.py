import re
import requests
import frappe

def before_insert(doc, method=None):
    if not getattr(doc, "application_id", None):
        doc.application_id = frappe.model.naming.make_autoname("DUC-APP-.#####")

def after_insert(doc, method=None):
    if not getattr(doc, "application_fee_amount", None):
        doc.application_fee_amount = 250.00

    if not getattr(doc, "application_fee_account", None):
        company = frappe.get_cached_value("Global Defaults", None, "default_company")
        if company:
            acc = frappe.db.get_value("Account", {"account_name": "Application Fees", "company": company})
            if acc:
                doc.application_fee_account = acc

    msg = (
        f"Your application form with the #{doc.application_id} is in Draft - "
        f"Pay 250ghc - Momo to 0249318768 using your application form ID as your reference number."
    )

    note = frappe.get_doc({
        "doctype": "Note",
        "title": f"Application {doc.application_id} - Payment Instructions",
        "content": msg,
        "public": 0
    })
    note.insert(ignore_permissions=True)

    try:
        send_application_sms(doc, msg)
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), f"DUC SMS failed for {doc.name}: {e}")

def _normalize_gh_msisdn(raw: str) -> str:
    if not raw:
        return ""
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("0") and len(digits) == 10:
        return "233" + digits[1:]
    if digits.startswith("233") and len(digits) == 12:
        return digits
    if len(digits) == 9:
        return "233" + digits
    return digits

def _get_arkesel_settings() -> dict:
    doc = frappe.get_single("Arkesel Settings")
    if not doc or not doc.enabled:
        raise frappe.ValidationError("Arkesel SMS is not enabled. Open Arkesel Settings to enable.")
    if not doc.api_key or not doc.sender_id:
        raise frappe.ValidationError("Arkesel Settings is incomplete (API Key/Sender ID).")
    return {"api_key": doc.api_key, "sender_id": doc.sender_id}

def send_application_sms(doc, message: str):
    to_raw = getattr(doc, "telephone", None) or getattr(doc, "emergency_contact", None)
    digits = re.sub(r"\D", "", to_raw or "")
    if not digits:
        return
    s = _get_arkesel_settings()
    url = "https://sms.arkesel.com/api/v2/sms/send"
    payload = {"recipient": [digits], "sender": s["sender_id"], "message": message}
    headers = {"api-key": s["api_key"], "Content-Type": "application/json"}
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        if resp.status_code != 200:
            frappe.log_error(f"Arkesel non-200: {resp.status_code} {resp.text}", "DUC SMS send warn")
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), f"Arkesel SMS exception: {e}")
