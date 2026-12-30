import os

from dotenv import load_dotenv

# Loading the variables from the .env file into the environment
# (the .env file is git-ignored so the key never ends up on GitHub)
load_dotenv()
API_KEY = os.getenv("API_KEY")
