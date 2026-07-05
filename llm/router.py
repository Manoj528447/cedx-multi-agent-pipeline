from llm.provider import LLMProvider

from core.config import get_settings

settings = get_settings()


class LLMRouter:

    def __init__(self):
        self.provider = LLMProvider()

    def generate(self, prompt):

        # Try cheap model first
        response = self.provider.generate(
            prompt,
            model=settings.LLM_MODEL_CHEAP,
        )

        if self._needs_escalation(response):

            print("\nEscalating to expensive model...\n")

            response = self.provider.generate(
                prompt,
                model=settings.LLM_MODEL_EXPENSIVE,
            )

            model_used = settings.LLM_MODEL_EXPENSIVE

        else:

            model_used = settings.LLM_MODEL_CHEAP

        return response, model_used

    def _needs_escalation(self, response):

        if response is None:
            return True

        if len(response.strip()) < 80:
            return True

        return False