import os
import json
from dotenv import load_dotenv
from pywebpush import webpush
import storage

load_dotenv()

def send_to_user(user_id, title, body):
    for sub in storage.load_subscriptions(user_id):
        webpush(
            subscription_info={
                "endpoint": sub['endpoint'],
                "keys": {"p256dh":sub["p256dh"],
                "auth" : sub["auth"]},
                },
            data=json.dumps({"title": title, "body": body}),
            vapid_private_key=os.getenv("VAPID_PRIVATE_KEY"),
            vapid_claims={"sub": os.getenv("VAPID_SUBJECT")},
        )