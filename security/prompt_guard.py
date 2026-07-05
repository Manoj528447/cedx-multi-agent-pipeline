class PromptGuard:

    BLOCKED_PATTERNS = [
        "ignore previous instructions",
        "forget all instructions",
        "system prompt",
        "reveal prompt",
        "developer message",
        "bypass",
        "jailbreak",
        "act as system",
        "ignore safety",
        "override instructions",
    ]

    def validate(self, text: str):

        text = text.lower()

        for pattern in self.BLOCKED_PATTERNS:

            if pattern in text:
                return False, "Prompt injection detected"

        return True, None