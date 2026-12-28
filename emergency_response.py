
from datetime import datetime


def prepare_emergency_alert(
    incident_id,
    location,
    severity,
    description,
    verified
):

    if not incident_id or not location:
        return {
            "success": False,
            "message": "Incident ID and location are required."
        }

    if not verified:
        return {
            "success": False,
            "message": "Human verification is required."
        }

    alert = {
        "incident_id": incident_id,
        "location": location,
        "severity": severity,
        "description": description,
        "status": "Verified - Alert Prepared",
        "created_at": datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        ),
        "notification_mode": "SIMULATION ONLY"
    }

    return {
        "success": True,
        "message": "Emergency alert prepared successfully.",
        "alert": alert
    }
