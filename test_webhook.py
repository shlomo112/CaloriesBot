"""Send a signed fake WhatsApp message to the local server.

Usage: python test_webhook.py "200 גרם חזה עוף וכוס אורז"
Note: the bot will try to send the reply to the fake number below via the real
WhatsApp API, which fails (and is logged). Put your own test number in TEST_PHONE
to receive the reply.
"""
import hashlib
import hmac
import json
import os
import sys
import time
import urllib.request

from dotenv import load_dotenv

load_dotenv()

TEST_PHONE = os.getenv("TEST_PHONE", "972500000000")
text = sys.argv[1] if len(sys.argv) > 1 else "2 eggs and a slice of bread"

data = {
    "object": "whatsapp_business_account",
    "entry": [{
        "changes": [{
            "value": {
                "messages": [{
                    "id": f"wamid.test-{time.time()}",
                    "from": TEST_PHONE,
                    "text": {"body": text},
                    "type": "text"
                }]
            }
        }]
    }]
}

encoded = json.dumps(data).encode()
signature = hmac.new(os.environ["WHATSAPP_APP_SECRET"].encode(), encoded,
                     hashlib.sha256).hexdigest()

req = urllib.request.Request(
    "http://localhost:8000/webhook",
    data=encoded,
    headers={"Content-Type": "application/json",
             "X-Hub-Signature-256": f"sha256={signature}"},
    method="POST"
)
response = urllib.request.urlopen(req)
print(response.status, response.read())
