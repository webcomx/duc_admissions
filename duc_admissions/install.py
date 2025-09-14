import frappe

def after_install():
    try:
        company = frappe.get_cached_value("Global Defaults", None, "default_company")
        if not company:
            return
        exists = frappe.db.exists("Account", {"account_name": "Application Fees", "company": company})
        if exists:
            return
        parent_income = frappe.db.get_value("Account", {"company": company, "is_group": 1, "root_type": "Income"})
        if not parent_income:
            return
        acc = frappe.get_doc({
            "doctype": "Account",
            "account_name": "Application Fees",
            "company": company,
            "is_group": 0,
            "root_type": "Income",
            "parent_account": parent_income,
        })
        acc.insert()
    except Exception:
        frappe.log_error(frappe.get_traceback(), "DUC after_install error")
