from llm.router import LLMRouter


class SecondApproverAgent:

    def __init__(self):
        self.router = LLMRouter()

    def approve(self, record, verifier_result):

        prompt = f"""
You are the final approval authority.

The verifier has already reviewed this application.

Application:
{record}

Verifier Decision:
{verifier_result}

If you agree, return:

APPROVED

Otherwise return:

REJECTED

Then explain your reason in one sentence.
"""

        response, model = self.router.generate(prompt)

        return {
            "decision": response,
            "model": model,
        }