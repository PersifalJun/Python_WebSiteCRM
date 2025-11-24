import os

JAVA_API_BASE = os.getenv("JAVA_API_BASE", "http://crm:8080")
JAVA_API_TIMEOUT = int(os.getenv("JAVA_API_TIMEOUT", "30"))

JAVA_API_ENDPOINTS = {
    "create_lead": "/api/leads",
}
