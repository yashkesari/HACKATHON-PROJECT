from datetime import datetime, timezone
from uuid import uuid4


def generate_report(data):

    if not isinstance(data, dict):
        raise ValueError("Invalid patient data")

    identification = data.get("identification") or {}
    location = data.get("location") or {}

    if not isinstance(identification, dict):
        raise ValueError("Invalid identification data")

    if not isinstance(location, dict):
        raise ValueError("Invalid location data")

    report = {
        "report_id": str(uuid4())[:8].upper(),

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "patient_name": data.get(
            "patient_name", "Unknown"
        ),

        "age": data.get("age", "Unknown"),

        "bite_time": data.get(
            "bite_time", "Unknown"
        ),

        "bite_site": data.get(
            "bite_site", "Unknown"
        ),

        "symptoms": data.get("symptoms", []),

        "snake_observations": data.get(
            "snake_observations", []
        ),

        "location": {
            "latitude": location.get("latitude"),
            "longitude": location.get("longitude")
        },

        "identification": {
            "mode": identification.get(
                "mode", "unknown"
            ),
            "possible_species": (
                identification.get("possible_species", [])
                if identification.get("mode") == "live"
                else []
            ),
            "status": "Unconfirmed"
        },

        "hospital_antivenom_status": "Not verified",

        "medical_notice": (
            "Reported observations and unverified AI estimates. "
            "Not a clinical diagnosis. Do not delay emergency "
            "care for snake identification."
        )
    }

    return report
