SCHEDULE_SCHEMA = {
    "type": "object",
    "properties": {
        "proposals": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "activities": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "activity_id": {"type": "string"},
                                "name": {"type": "string"},
                                "start": {"type": "string"},
                                "end": {"type": "string"}
                            },
                            "required": ["activity_id", "name", "start", "end"]
                        }
                    },
                    "reasoning": {"type": "string"}
                },
                "required": ["activities", "reasoning"]
            }
        },
        "assumptions": {
            "type": "array",
            "items": {"type": "string"}
        },
        "missing_information": {
            "type": "array",
            "items": {"type": "string"}
        },
        "observations": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": [
        "proposals",
        "assumptions",
        "missing_information",
        "observations"
    ]
}