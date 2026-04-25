import httpx
from tenacity import retry, stop_after_attempt, retry_if_result, wait_exponential, retry_if_exception_type

PROVIDER_URL = "http://localhost:3001/v1/notify"
API_KEY = "test-dev-2026"


def _is_retryable(response: httpx.Response) -> bool:
    return response.status_code in (429, 500)


@retry(
    retry=retry_if_result(_is_retryable) | retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=1, max=10)
)
async def send_notification(to: str, message: str, type: str) -> httpx.Response:
    async with httpx.AsyncClient() as client:
        response = await client.post(
            PROVIDER_URL,
            json={"to": to, "message": message, "type": type},
            headers={"X-Api-Key": API_KEY},
            timeout=10.0
        )
        return response
