from . import __version__ as app_version

app_name = "duc_admissions"
app_title = "DUC Admissions"
app_publisher = "DUC"
app_description = "Admissions with Application ID + SMS + Billing"
app_email = "admin@example.com"
app_license = "MIT"

doctype_js = {
    "Admission Application": "public/js/admission_application_client.js"
}

doc_events = {
    "Admission Application": {
        "before_insert": "duc_admissions.api.admission_events.before_insert",
        "after_insert": "duc_admissions.api.admission_events.after_insert",
    }
}

fixtures = [
    {"dt": "DocType", "filters": [["module", "=", "DUC Admissions"], ["custom", "=", 1]]},
    {"dt": "Custom Field", "filters": [["module", "=", "DUC Admissions"]]},
    {"dt": "Property Setter", "filters": [["module", "=", "DUC Admissions"]]},
    {"dt": "Client Script", "filters": [["module", "=", "DUC Admissions"]]},
]

after_install = "duc_admissions.install.after_install"
