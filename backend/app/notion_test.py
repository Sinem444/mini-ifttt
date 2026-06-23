from dotenv import load_dotenv
import os
import requests

load_dotenv()

token = os.getenv("NOTION_API_TOKEN")

headers = {
    "Authorization": f"Bearer {token}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}

res = requests.post(
    "https://api.notion.com/v1/search",
    headers=headers,
    json={"page_size": 20}
)

print("STATUS:", res.status_code)

data = res.json()

for item in data.get("results", []):
    obj = item.get("object")
    item_id = item.get("id")
    title = "NO_TITLE"

    if obj == "database":
        title_parts = item.get("title", [])
        if title_parts:
            title = title_parts[0].get("plain_text", "NO_TITLE")

    elif obj == "page":
        props = item.get("properties", {})
        for prop in props.values():
            if prop.get("type") == "title" and prop.get("title"):
                title = prop["title"][0].get("plain_text", "NO_TITLE")
                break

    print(obj, "|", title, "|", item_id)
