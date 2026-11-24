import os

from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY")

if __name__ == "__main__":
    print(f"API Key successfully fetched: {API_KEY}")
