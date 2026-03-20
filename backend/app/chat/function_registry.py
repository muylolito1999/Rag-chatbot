"""
Registry of tools (functions) available to the LLM via OpenAI function calling.

To add a new Spring Boot API integration:
1. Add a tool definition dict to TOOLS below
2. Add the corresponding method in services/springboot_client.py
3. Map the function name in TOOL_HANDLERS (see rag_chain.py)
"""

TOOLS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "get_user_medications",
            "description": "Get the current medications/pills a user is taking. Use this when the user asks about their medications, prescriptions, or pills.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user whose medications to retrieve",
                    }
                },
                "required": ["user_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_appointments",
            "description": "Get upcoming appointments for a user. Use this when the user asks about their scheduled appointments or visits.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user whose appointments to retrieve",
                    }
                },
                "required": ["user_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_profile",
            "description": "Get profile information for a user. Use this when you need user details like name, contact info, or account status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The ID of the user whose profile to retrieve",
                    }
                },
                "required": ["user_id"],
            },
        },
    },
]
