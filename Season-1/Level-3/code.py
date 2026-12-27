from pathlib import Path
from flask import Flask, request

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent


class TaxPayer:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.prof_picture = None
        self.tax_form_attachment = None

    @staticmethod
    def _file_in_directory(path):
        if not path:
            return None
        try:
            candidate = (BASE_DIR / path).resolve()
            if not candidate.is_relative_to(BASE_DIR) or not candidate.is_file():
                return None
        except (OSError, ValueError, TypeError):
            return None
        return str(candidate)

    def get_prof_picture(self, path=None):
        return self._file_in_directory(path)

    def get_tax_form_attachment(self, path=None):
        if not path:
            raise Exception("Error: Tax form is required for all users")
        return self._file_in_directory(path)


@app.route("/")
def source():
    payer = TaxPayer("foo", "bar")
    path = request.args["input"]
    payer.get_tax_form_attachment(path)
    payer.get_prof_picture(path)
    return ""
