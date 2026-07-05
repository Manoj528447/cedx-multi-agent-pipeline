from openai import OpenAI
from core.config import get_settings
from services.retry_service import RetryService
settings = get_settings()
class LLMProvider:
    def __init__(self):
        self.client = OpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
            timeout=60.0,
        )
        self.retry = RetryService()
    def generate(self, prompt: str, model: str | None = None) -> str:
        model_name = model or settings.LLM_MODEL_CHEAP
        def call():
            try:
                response = self.client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt,
                        }
                    ],
                    temperature=0,
                )
                return response.choices[0].message.content
            except Exception as e:
                raise RuntimeError(f"LLM request failed: {e}")
        return self.retry.execute(call)