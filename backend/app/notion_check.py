import os
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

token = os.getenv("NOTION_API_TOKEN")

headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

payload = {
    "filter": {
        "property": "object",
        "value": "database"
    }
}

response = requests.post(
    "https://api.notion.com/v1/search",
    headers=headers,
    json=payload,
    timeout=15
)

print("STATUS:", response.status_code)
print(response.text)