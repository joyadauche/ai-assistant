import os
from dotenv import load_dotenv

load_dotenv()

EXPECTED_TOKEN = os.getenv("MCP_TOKEN")

def authenticate(token):
  if token != EXPECTED_TOKEN:
    raise PermissionError("Authentication Failed.")

  return True