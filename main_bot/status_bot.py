import requests
from pymongo import MongoClient
from collections import defaultdict

# ================= CONFIG =================

WEBHOOK_URL = (
    "https://chat.googleapis.com/v1/spaces/AAQAdbsdGSA/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=DuGjmrdlJwUP723EUEtwpPh4EakrWhtunQIKxMUh8oI"
)

MONGO_URI = "mongodb://XB-3619:4adHheb1Y&TN6%21PW%23gD@15.235.80.77:27017/?authSource=admin"
DB_NAME = "XB_3619_quickcommerce_india_api"
COLLECTION_NAME = "input_keywords"

PLATFORMS = {
    "Amazon Fresh": "amazon_fresh_status",
    "Bigbasket": "bigbasket_status",
    # "Swiggy Instamart": "instamart_status",
    "Blinkit": "blinkit_status",
    "Zepto": "zepto_status"
}

# =========================================

client = MongoClient(MONGO_URI)
collection = client[DB_NAME][COLLECTION_NAME]


def calculate_progress(api_key):
    docs = list(collection.find({"api_key": api_key}))

    total = len(docs)
    done = 0

    # ✅ DONE only if ALL platform statuses are "done"
    for doc in docs:
        if all(doc.get(field) == "done" or doc.get(field) == "not_found" for field in PLATFORMS.values()):
            done += 1

    pending = total - done

    platform_stats = defaultdict(lambda: {"Running": 0, "Pending": 0, "Done": 0})

    for doc in docs:
        for platform, field in PLATFORMS.items():
            status = doc.get(field, "pending")

            if status == "done":
                platform_stats[platform]["Done"] += 1
            elif status == "running":
                platform_stats[platform]["Running"] += 1
            elif status == "not_found":
                platform_stats[platform]["Done"] += 1
            else:
                platform_stats[platform]["Pending"] += 1

    return total, done, pending, platform_stats


def build_message(api_key):
    total, done, pending, platform_stats = calculate_progress(api_key)

    lines = []
    lines.append("📊 *Current Keyword Statistics*")
    lines.append("")
    lines.append("*Overall Counts:*")
    lines.append(f"• Total Keywords: {total}")
    lines.append(f"• Done: {done}")
    lines.append(f"• Pending: {pending}")
    lines.append("")
    lines.append("*Platform-wise Status:*")
    lines.append("")
    lines.append("```")
    lines.append("| Platform           | Running | Pending | Done |")
    lines.append("|--------------------|---------|---------|------|")

    for platform, stats in platform_stats.items():
        lines.append(
            f"| {platform:<18} | "
            f"{stats['Running']:^7} | "
            f"{stats['Pending']:^7} | "
            f"{stats['Done']:^4} |"
        )

    lines.append("```")

    return "\n".join(lines)


def send_to_google_chat(api_key):
    message = build_message(api_key)

    payload = {
        "text": message
    }

    response = requests.post(WEBHOOK_URL, json=payload, timeout=10)

    if response.status_code == 200:
        print("✅ Message sent successfully")
    else:
        print("❌ Failed to send message")
        print(response.status_code, response.text)


# ================= RUN =================

if __name__ == "__main__":
    API_KEY_FROM_CLIENT = "9noci65oeogu990eag2zlrzu1"  # <-- replace or pass dynamically
    send_to_google_chat(API_KEY_FROM_CLIENT)
