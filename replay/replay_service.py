import json


class ReplayService:

    def replay(self, package_path):

        with open(package_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        print("\n========== REPLAY ==========\n")

        print("Record ID :", data["record_id"])
        print("Owner     :", data["owner"])
        print("Loan      :", data["loan_amount"])

        print("\nSummary\n")
        print(data["summary"])

        print("\nGenerated At")
        print(data["generated_at"])

        print("\n============================")