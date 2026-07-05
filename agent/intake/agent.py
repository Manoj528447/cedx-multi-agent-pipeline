from agent.intake.parser import IntakeParser
from agent.intake.repository import IntakeRepository
class IntakeAgent:
    def __init__(self):
        self.parser = IntakeParser()
        self.repository = IntakeRepository()
    def load_all_records(self):
        records = []
        records.extend(
            self.parser.parse_json_feed("seed/feed.json")
        )
        records.extend(
            self.parser.parse_eml_folder("seed/inbox")
        )
        records.extend(
            self.parser.parse_pdf_folder("seed/inbox")
        )
        for record in records:
            self.repository.save(record)
        return records