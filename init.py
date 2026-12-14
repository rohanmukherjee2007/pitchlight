import os

from dotenv import load_dotenv

# Loading the variables from the .env file into the environment
# (the .env file is git-ignored so the key never ends up on GitHub)
load_dotenv()
API_KEY = os.getenv("API_KEY")

# Running this file directly is a quick check that the key is being read correctly
if __name__ == "__main__":
    print(f"API Key successfully fetched: {API_KEY}")
