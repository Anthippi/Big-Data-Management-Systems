import time, math, json
from database import db

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    return R * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))

def handle_start_event(event_id):
    if not db.exists(f"event:{event_id}"): return False, "Event does not exist"
    db.sadd("active_events", event_id)
    return True, "Success"

def handle_stop_event(event_id):
    if not db.sismember("active_events", event_id): return False, "Event is not active"
    db.srem("active_events", event_id)
    return True, "Success"

def find_nearby_events(x, y):
    nearby = []
    for event_id in db.smembers("active_events"):
        data = db.hgetall(f"event:{event_id}")
        if not data: continue
        if haversine(x, y, float(data.get("lat", 0)), float(data.get("long", 0))) <= float(data.get("radius", 0)):
            nearby.append(event_id)
    return nearby

def handle_checkin(email, event_id):
    if not db.sismember("active_events", event_id): return False, "Event is not active"
    data = db.hgetall(f"event:{event_id}")
    audience = data.get("audience", "0")
    if audience != "0":
        allowed = [e.strip() for e in audience.split(",") + data.get("special_participants", "").split(",")]
        if email not in allowed: return False, "Not invited"
    
    db.zadd(f"event:{event_id}:participants", mapping={email: int(time.time())})
    db.rpush("logs", f"checkin:{email}:{event_id}")
    return True, "Success"

def handle_checkout(email, event_id):
    db.zrem(f"event:{event_id}:participants", email)
    db.rpush("logs", f"checkout:{email}:{event_id}")

def handle_post_to_chat(email, event_id, text):
    if not db.zscore(f"event:{event_id}:participants", email): return False, "User not in event"
    msg = {"timestamp": int(time.time()), "email": email, "text": text}
    db.rpush(f"event:{event_id}:chat", json.dumps(msg))
    return True, "Success"

def get_user_posts_logic(email):
    user_posts = []
    for eid in db.smembers("active_events"):
        for rp in db.lrange(f"event:{eid}:chat", 0, -1):
            post = json.loads(rp)
            if post["email"] == email: user_posts.append({"timestamp": post["timestamp"], "text": post["text"]})
    user_posts.sort(key=lambda x: x["timestamp"])
    return user_posts
