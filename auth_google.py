from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import os

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
]
TOKEN = "token.json"

creds = None
if os.path.exists(TOKEN):
    creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)

if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        flow = InstalledAppFlow.from_client_secrets_file(
            "credentials.json",
            SCOPES,
            redirect_uri="http://localhost:8080/"
        )
        creds = flow.run_local_server(port=8080, open_browser=True)

    with open(TOKEN, "w") as f:
        f.write(creds.to_json())
    print("Token guardado en token.json")

print("Autenticado correctamente.")
print("Ahora ejecuta: python upload_sheets.py")
