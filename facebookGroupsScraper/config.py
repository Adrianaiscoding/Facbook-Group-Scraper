import os
from dotenv import load_dotenv

load_dotenv()

FB_EMAIL = os.getenv('FB_EMAIL')
FB_PASSWORD = os.getenv('FB_PASSWORD')
SCROLL_PAUSE_TIME = 2
MAX_RETRIES = 3 