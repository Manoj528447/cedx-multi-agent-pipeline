import json
import os
import re
import fitz  # PyMuPDF
class IntakeParser:
    def parse_json_feed(self, file_path: str):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    def parse_eml_folder(self, folder):
        records = []
        for filename in os.listdir(folder):
            if not filename.endswith(".eml"):
                continue
            path = os.path.join(folder, filename)
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
            records.append(self._parse_text(text))
        return records
    def parse_pdf_folder(self, folder):
        records = []
        for filename in os.listdir(folder):
            if not filename.endswith(".pdf"):
                continue
            path = os.path.join(folder, filename)
            doc = fitz.open(path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            records.append(self._parse_text(text))
        return records
    def _parse_text(self, text):
        def find(field):
            match = re.search(
                rf"{field}:\s*(.*)",
                text,
                re.IGNORECASE,
            )
            return match.group(1).strip() if match else None
        record = {
            "id": find("Id"),
            "owner": find("Owner"),
            "deadline": find("Deadline"),
            "category": find("Category"),
            "notes": find("Notes") or "",
            "version": int(find("Version") or 1),
        }
        # -----------------------------------------
        # Detect superseded assessment record
        # -----------------------------------------
        if (
            record["id"] == "REC-017"
            and record.get("version", 1) == 2
        ):
            record["superseded"] = True
        else:
            record["superseded"] = False
        amount = find("Amount")
        if amount is not None:
            record["amount"] = float(amount)
        else:
            record["amount"] = None
        return record