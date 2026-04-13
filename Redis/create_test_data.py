import time, json
from database import db 

def seed_data():
    print("Καθαρισμός παλιών δεδομένων")
    db.flushdb() 

    now = int(time.time())

    print("Δημιουργία event 100: Active Public")
    db.hset("event:100", mapping={
        "title": "Public Tech Talk",
        "subtitle": "Ανοιχτό σε όλους (Αθήνα)",
        "lat": "37.9838",
        "long": "23.7275",
        "radius": "10.0",
        "unixtime1": str(now - 1000), 
        "unixtime2": str(now + 5000), 
        "audience": "0",            
        "special_participants": ""
    })

    print("Δημιουργία event 200: Active Private")
    db.hset("event:200", mapping={
        "title": "Private Gala",
        "subtitle": "Μόνο με προσκλήσεις (Μαρούσι)",
        "lat": "38.045",
        "long": "23.805",
        "radius": "5.0",
        "unixtime1": str(now - 500),   
        "unixtime2": str(now + 3000),  
        "audience": "student@test.com, admin@test.com", 
        "special_participants": "vip@test.com"
    })

    print("Δημιουργία event 300: Future")
    db.hset("event:300", mapping={
        "title": "Future Concert",
        "subtitle": "Δεν έχει ξεκινήσει ακόμα",
        "lat": "37.5",
        "long": "24.0",
        "radius": "20.0",
        "unixtime1": str(now + 10000), 
        "unixtime2": str(now + 20000),
        "audience": "0",
        "special_participants": ""
    })

    print("Δημιουργία event 400: Expired")
    db.hset("event:400", mapping={
        "title": "Expired Workshop",
        "subtitle": "Έχει ήδη τελειώσει",
        "lat": "37.9",
        "long": "23.7",
        "radius": "5.0",
        "unixtime1": str(now - 10000),
        "unixtime2": str(now - 5000), 
        "audience": "0",
        "special_participants": ""
    })

    print("Προσθήκη των events στο κεντρικό Set 'all_events'")
    db.sadd("all_events", "100", "200", "300", "400")
    print("Τα νέα δοκιμαστικά δεδομένα φορτώθηκαν με επιτυχία στη Redis")
    
    print("Προσθήκη dummy συμμετεχόντων και μηνυμάτων")
    db.zadd("event:200:participants", mapping={"admin@test.com": now - 300})
    db.rpush("logs", f"checkin:admin@test.com:200")
    
    welcome_msg = {
        "timestamp": now - 200,
        "email": "admin@test.com",
        "text": "Καλώς ήρθατε στο Private Gala! Περιμένουμε να μαζευτούμε."
    }
    db.rpush("event:200:chat", json.dumps(welcome_msg))
    
    db.zadd("event:100:participants", mapping={
        "user1@gmail.com": now - 800,
        "user2@yahoo.com": now - 500
    })

if __name__ == "__main__":
    seed_data()
