import streamlit as st
from fastapi import FastAPI
from pydantic import BaseModel
import time
from collections import defaultdict, deque

# -------------------------------
# FASTAPI BACKEND
# -------------------------------
app = FastAPI()

# Data structures
queues = defaultdict(deque)         
topics = defaultdict(list)          
sub_messages = defaultdict(deque)   

class ProduceRequest(BaseModel):
    queue: str
    message: str
    ttl: int

class ConsumeRequest(BaseModel):
    queue: str


class SubscribeRequest(BaseModel):
    topic: str
    subscriber_id: str


class PublishRequest(BaseModel):
    topic: str
    message: str


class ReceiveRequest(BaseModel):
    subscriber_id: str


# Endpoints
@app.post("/produce")
def produce(req: ProduceRequest):
    expiry_time = time.time() + req.ttl
    queues[req.queue].append((req.message, expiry_time))
    return {"status": "success", "queue": req.queue, "message": req.message}


@app.post("/consume")
def consume(req: ConsumeRequest):
    q = queues[req.queue]
    now = time.time()
    while q and q[0][1] < now:  
        q.popleft()
    if q:
        msg, _ = q.popleft()
        return {"status": "success", "message": msg}
    return {"status": "empty", "message": None}


@app.post("/subscribe")
def subscribe(req: SubscribeRequest):
    if req.subscriber_id not in topics[req.topic]:
        topics[req.topic].append(req.subscriber_id)
    return {"status": "subscribed", "topic": req.topic, "subscriber_id": req.subscriber_id}


@app.post("/publish")
def publish(req: PublishRequest):
    if req.topic not in topics:
        return {"status": "error", "message": "No subscribers for this topic"}
    for sub in topics[req.topic]:
        sub_messages[sub].append(req.message)
    return {"status": "success", "topic": req.topic, "message": req.message}


@app.post("/receive")
def receive(req: ReceiveRequest):
    q = sub_messages[req.subscriber_id]
    if q:
        msg = q.popleft()
        return {"status": "success", "message": msg}
    return {"status": "empty", "message": None}



