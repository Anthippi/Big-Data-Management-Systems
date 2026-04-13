import time
from database import db

def run_scheduler():
    print("[Scheduler] Started...")
    while True:
        current_time = int(time.time())
        for eid in db.smembers("all_events"):
            data = db.hgetall(f"event:{eid}")
            if not data: continue
            if int(data['unixtime1']) <= current_time <= int(data['unixtime2']):
                db.sadd("active_events", eid)
            else:
                db.srem("active_events", eid)
        time.sleep(60)
