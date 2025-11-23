import os

JAVA_API_BASE = os.getenv("JAVA_API_BASE", "http://host.docker.internal:8080")
JAVA_API_TIMEOUT = int(os.getenv("JAVA_API_TIMEOUT", "6"))

JAVA_API_ENDPOINTS = {
    "create_lead": "/api/leads",
}
