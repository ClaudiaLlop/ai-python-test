import httpx
import re
import json

AI_URL = "http://localhost:3001/v1/ai/extract"
API_KEY = "test-dev-2026"

SYSTEM_PROMPT = (
    "You are a data extractor API. Your ONLY job is to parse the user's intent into structured JSON.\n"
    "Given a user message describing a notification to send,"
    "extract the following fields and return ONLY a valid JSON object with no extra text. \n"
    "Return EXACTLY this JSON format, nothing else:"
    '{"to": "<recipient>}", "message": "<message body>", "type": "<email|sms>"}\n\n'
    "Rules:\n"
    "- ALWAYS use these exact field names: to, message, type\n"
    '- "type" must be exactly "email" or "sms".\n'
    '- "to" must be the recipient address (email or phone number).\n'
    '- "message" must be the content the user wants to send.\n'
    "- Do NOT wrap the JSON in markdown code blocks.\n"
    "- Return ONLY the JSON object, nothing else."
)

FIELD_ALIASES = {
    "to": ["to", "recipient", "destinatario", "email", "phone"],
    "message": ["message", "body", "mensaje", "text", "content"],
    "type": ["type", "tipo", "channel", "via", "canal"]
}


def _resolve_field(data: dict, aliases: list[str]) -> str | None:
    for alias in aliases:
        for key in data:
            if key.lower() == alias:
                return data[key]
    return None


def _clean_response(raw: str) -> str:
    cleaned = raw.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _parse_json(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    try:
        return json.loads(text.replace("'", '"'))
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Could not parse JSON from AI response: {text}")


def _validate_extraction(data: dict) -> dict:
    resolved = {}
    for field, aliases in FIELD_ALIASES.items():
        value = _resolve_field(data, aliases)
        if not value:
            raise ValueError(f"Missing required field: {field}")
        resolved[field] = str(value).strip()

    if resolved["type"] not in ("email", "sms"):
        raise ValueError(f"Invalid notification type: {resolved['type']}")

    return resolved


async def extract_notification(user_input: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            AI_URL,
            json={
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_input}
                ]
            },
            headers={"X-API-Key": API_KEY},
            timeout=30.0
        )
    if response.status_code != 200:
        raise ValueError(f"AI API returned status {response.status_code}: {response.text}")

    body = response.json()
    raw_content = body["choices"][0]["message"]["content"]

    cleaned = _clean_response(raw_content)
    parsed = _parse_json(cleaned)
    return _validate_extraction(parsed)
