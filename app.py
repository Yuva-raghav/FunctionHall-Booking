from fastapi import FastAPI
from main import (
    load_data,
    get_regions,
    get_available_halls
)

app = FastAPI()

# simple in-memory sessions
sessions = {}

@app.post("/message")
def chat(user_id: str, message: str):
    message = message.strip().lower()
    session = sessions.get(user_id, {})

    records, hall_col, region_col, date_cols = load_data()

    # STEP 1: GREETING
    if message in ["hi", "hii", "hello"] and not session:
        regions = get_regions(records, region_col)

        reply = (
            "👋 Welcome to Mandapam Booking Service 🙏\n\n"
            "Please select your preferred region:\n"
        )
        for i, r in enumerate(regions, start=1):
            reply += f"{i}. {r}\n"

        sessions[user_id] = {
            "step": "region",
            "regions": regions
        }
        return {"reply": reply}

    # STEP 2: REGION SELECTION
    if session.get("step") == "region" and message.isdigit():
        idx = int(message) - 1
        regions = session["regions"]

        if 0 <= idx < len(regions):
            selected_region = regions[idx]
            session["region"] = selected_region
            session["step"] = "date"

            reply = "📅 Select function date:\n"
            for i, d in enumerate(date_cols, start=1):
                reply += f"{i}. {d}\n"

            return {"reply": reply}

        return {"reply": "❌ Invalid region number. Try again."}

    # STEP 3: DATE SELECTION
    if session.get("step") == "date" and message.isdigit():
        idx = int(message) - 1

        if 0 <= idx < len(date_cols):
            selected_date = date_cols[idx]
            region = session["region"]

            halls = get_available_halls(
                records, hall_col, region_col, region, selected_date
            )

            sessions.pop(user_id)

            if halls:
                reply = (
                    "✅ Available Function Halls:\n\n"
                    + "\n".join(f"🏛️ {h}" for h in halls)
                )
            else:
                reply = (
                    "😔 Sorry, no function halls are available "
                    "in this region on the selected date."
                )

            return {"reply": reply}

        return {"reply": "❌ Invalid date number. Try again."}

    return {"reply": "Please say *Hi* to start 😊"}
