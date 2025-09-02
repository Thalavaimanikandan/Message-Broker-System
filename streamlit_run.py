import streamlit as st
import requests

BASE_URL = "http://127.0.0.1:8000"

st.title("🟢 Message Broker Interface")
st.sidebar.title("🔀 Select Mode")
mode = st.sidebar.radio("Choose mode", ["Point-to-Point", "Publish-Subscribe"])


# -------------------------------
# Helper function
# -------------------------------
def safe_post(endpoint, payload):
    try:
        res = requests.post(f"{BASE_URL}{endpoint}", json=payload, timeout=5)
        if res.status_code == 200:
            return res.json()
        else:
            return {"error": f"Status {res.status_code}", "detail": res.text}
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


# -------------------------------
# Point-to-Point UI
# ------------------------------
if mode == "Point-to-Point":
    st.header("📦 Point-to-Point Queue")

    action = st.radio("Action", ["Produce", "Consume"])

    if action == "Produce":
        queue = st.text_input("Queue Name", value="my_queue")
        message = st.text_input("Message")
        ttl = st.number_input("TTL (seconds)", value=30, step=1, format="%d")

        if st.button("Send Message"):
            payload = {"queue": queue, "message": message, "ttl": ttl}
            st.json(safe_post("/produce", payload))

    elif action == "Consume":
        queue = st.text_input("Queue Name to Consume", value="my_queue")
        if st.button("Consume"):
            payload = {"queue": queue}
            st.json(safe_post("/consume", payload))


# -------------------------------
# Publish-Subscribe UI
# -------------------------------
elif mode == "Publish-Subscribe":
    st.header("📢 Publish-Subscribe")

    action = st.radio("Action", ["Subscribe", "Publish", "Receive"])

    if action == "Subscribe":
        topic = st.text_input("Topic", value="news")
        subscriber_id = st.text_input("Subscriber ID", value="user123")
        if st.button("Subscribe"):
            payload = {"topic": topic, "subscriber_id": subscriber_id}
            st.json(safe_post("/subscribe", payload))

    elif action == "Publish":
        topic = st.text_input("Topic", value="news")
        message = st.text_input("Message")
        if st.button("Publish"):
            payload = {"topic": topic, "message": message}
            st.json(safe_post("/publish", payload))

    elif action == "Receive":
        subscriber_id = st.text_input("Subscriber ID", value="user123")
        if st.button("Receive Message"):
            payload = {"subscriber_id": subscriber_id}
            st.json(safe_post("/receive", payload))