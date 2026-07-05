from agent.orchestrator.validator import RecordValidator
from services.exception_service import ExceptionService


class OrchestratorAgent:

    def __init__(self):
        self.validator = RecordValidator()
        self.exception_service = ExceptionService()

    def process(self, record):

        valid, reason = self.validator.validate(record)

        if not valid:
            self.exception_service.add(
                record["id"],
                reason,
                record,
            )

            print(f"{record['id']} -> Exception Queue ({reason})")
            return {
              "valid": False,
              "reason_code": reason,
            }

        print(f"{record['id']} -> Worker Agent")
        return {
         "valid": True,
         "reason_code": None,
        }