import requests
import threading
import time

BASE_URL = "http://127.0.0.1:5000"
EVENT_ID = "100" 
NUM_USERS = 50 

def simulate_user_activity(user_id):
    email = f"user_{user_id}@loadtest.com"
    
    requests.post(f"{BASE_URL}/checkin", json={"email": email, "event-id": EVENT_ID})
    
    requests.post(f"{BASE_URL}/post-to-chat", json={
        "email": email,
        "event-id": EVENT_ID,
        "text": f"Hello από τον χρήστη {user_id} Το σύστημα αντέχει;"
    })

print(f"Ξεκινάει το Stress Test: {NUM_USERS} χρήστες θα κάνουν Check-in και θα στείλουν μήνυμα ταυτόχρονα...")
start_time = time.time()

threads = []
for i in range(NUM_USERS):
    t = threading.Thread(target=simulate_user_activity, args=(i,))
    threads.append(t)
    t.start()

for t in threads:
    t.join()

end_time = time.time()
print(f"Το Stress Test ολοκληρώθηκε σε {round(end_time - start_time, 2)} δευτερόλεπτα!")

res = requests.get(f"{BASE_URL}/num-participants?event-id={EVENT_ID}")
print(f"Σύνολο συμμετεχόντων στο Event {EVENT_ID} αυτή τη στιγμή: {res.json()['num_participants']}")