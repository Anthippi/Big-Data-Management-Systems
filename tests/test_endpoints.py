import requests

BASE_URL = "http://127.0.0.1:5000"

print("--- 1. Ζητάμε τα ενεργά events ---")
res = requests.get(f"{BASE_URL}/get-events")
print(res.json())
print("-" * 40)

print("--- 2. Δοκιμή Check-in: Άκυρος χρήστης σε private event ---")
res = requests.post(f"{BASE_URL}/checkin", json={
    "email": "hacker@test.com", 
    "event-id": "200"
})
print("Αποτέλεσμα (πρέπει να φάει άκυρο):", res.json())
print("-" * 40)

print("--- 3. Δοκιμή Check-in: Σωστός χρήστης σε private event ---")
res = requests.post(f"{BASE_URL}/checkin", json={
    "email": "student@test.com", 
    "event-id": "200"
})
print("Αποτέλεσμα (πρέπει να μπει):", res.json())
print("-" * 40)

print("--- 4. Στέλνουμε μήνυμα στο Chat του event 200 ---")
res = requests.post(f"{BASE_URL}/post-to-chat", json={
    "email": "student@test.com",
    "event-id": "200",
    "text": "Γεια σας! Μόλις μπήκα στο meeting!"
})
print("Κατάσταση αποστολής:", res.json())
print("-" * 40)

print("--- 5. Διαβάζουμε το Chat του event 200 ---")
res = requests.get(f"{BASE_URL}/get-posts?event-id=200")
print("Μηνύματα:", res.json())
print("-" * 40)

print("--- 6. Βλέπουμε τους συμμετέχοντες και την ώρα που μπήκαν ---")
res = requests.get(f"{BASE_URL}/get-participants?event-id=200")
print(res.json())

print("--- 7. Αναζήτηση events κοντά στην Αθήνα ---")
res = requests.get(f"{BASE_URL}/find-events?email=student@test.com&x=37.98&y=23.72")
print("Κοντινά events:", res.json())
print("-" * 40)

print("--- 8. Ζητάμε το ιστορικό μηνυμάτων ενός μόνο χρήστη ---")
res = requests.get(f"{BASE_URL}/get-user-posts?email=student@test.com")
print("Μηνύματα του student@test.com:", res.json())
print("-" * 40)

print("--- 9. Βλέπουμε τον συνολικό αριθμό συμμετεχόντων στο 200 ---")
res = requests.get(f"{BASE_URL}/num-participants?event-id=200")
print("Αριθμός ατόμων:", res.json())
print("-" * 40)

print("--- 10. Δοκιμή Check-out του φοιτητή ---")
res = requests.post(f"{BASE_URL}/checkout", json={
    "email": "student@test.com",
    "event-id": "200"
})
print("Αποτέλεσμα Check-out:", res.json())
print("-" * 40)

print("--- 11. Επιβεβαίωση Check-out νέος αριθμός συμμετεχόντων ---")
res = requests.get(f"{BASE_URL}/num-participants?event-id=200")
print("Αριθμός ατόμων μετά το check-out:", res.json())
print("-" * 40)

print("--- 12. Χειροκίνητη εκκίνηση μελλοντικού event (ID: 300) ---")
res = requests.post(f"{BASE_URL}/start-event", json={
    "event-id": "300"
})
print("Αποτέλεσμα Start:", res.json())
print("-" * 40)

print("--- 13. Χειροκίνητη διακοπή δημόσιου event (ID: 100) ---")
res = requests.post(f"{BASE_URL}/stop-event", json={
    "event-id": "100"
})
print("Αποτέλεσμα Stop:", res.json())
print("-" * 40)

print("--- 14. Επαλήθευση ενεργών events Μετά τις χειροκίνητες αλλαγές ---")
res = requests.get(f"{BASE_URL}/get-events")
print("Ενεργά events τώρα:", res.json())
print("-" * 40)

print("--- 15. Δοκιμή Check-in by admin ---")
res = requests.post(f"{BASE_URL}/checkin-byadmin", json={
    "email": "vip@test.com", 
    "event-id": "200"
})
print("Αποτέλεσμα admin Check-in:", res.json())
print("-" * 40)

print("--- 16. Δοκιμή Check-out by admin ---")
res = requests.post(f"{BASE_URL}/checkout-byadmin", json={
    "email": "vip@test.com", 
    "event-id": "200"
})
print("Αποτέλεσμα admin Check-out:", res.json())
print("-" * 40)