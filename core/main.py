
import os
import json
import requests

from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()

API_URL = os.getenv("OBSIDIAN_API_URL")
API_KEY = os.getenv("OBSIDIAN_API_KEY")

if not API_URL or not API_KEY:
    raise RuntimeError("Missing Obsidian API configuration.")

class ObsidianMemory:

    def __init__(self):
        self.session = requests.Session()

        self.session.headers.update({
            "Authorization": f"Bearer {API_KEY}"
        })

        self.session.verify = str(
	    Path(__file__).with_name("obsidian-local-rest-api.crt")
	)

    def search_notes(self, query, limit=10):
        url = f"{API_URL}/search/simple/"

        response = self.session.post(
            url,
            params={"query": query, "maxResults": limit}
        )

        response.raise_for_status()
        return response.json()

    def read_note(self, path):
        path = self.validate_path(path)

        url = f"{API_URL}/vault/{quote(path, safe='/')}"

        response = self.session.get(url)
        response.raise_for_status()

        return response.text

    def create_note(self, path, content):
        path = self.validate_path(path)

        url = f"{API_URL}/vault/{quote(path, safe='/')}"

        headers = {
            "Content-Type": "text/markdown",
            "If-None-Match": "*"
        }

        response = self.session.put(
            url,
            headers=headers,
            data=content.encode("utf-8")
        )

        response.raise_for_status()
        return "Note created successfully."

    @staticmethod
    def validate_path(path):
        path = path.replace("\\", "/").strip("/")

        parts = path.split("/")

        if (
            not path
            or any(part in ("", ".", "..") for part in parts)
            or parts[0].lower() == ".obsidian"
        ):
            raise ValueError("Invalid vault path.")

        return path


if __name__ == "__main__":

    memory = ObsidianMemory()

    print("Venus Memory Manager")
    print("--------------------")

    while True:

        print("\n1. Search notes")
        print("2. Read note")
        print("3. Create note")
        print("4. Exit")

        choice = input("\nSelect an option: ")

        try:
            if choice == "1":
                query = input("Search query: ")

                results = memory.search_notes(query)

                print(json.dumps(
                    results,
                    indent=2,
                    ensure_ascii=False
                ))

            elif choice == "2":
                path = input("Note path: ")

                content = memory.read_note(path)

                print("\n--- NOTE CONTENT ---\n")
                print(content)

            elif choice == "3":
                path = input("New note path: ")

                content = input("Note content: ")

                result = memory.create_note(path, content)

                print(result)

            elif choice == "4":
                break

            else:
                print("Invalid option.")

        except requests.RequestException as error:
            print(f"API error: {error}")

        except ValueError as error:
            print(f"Input error: {error}")
