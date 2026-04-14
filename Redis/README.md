# Project #1 – Redis / Key-Value Stores
## Big Data Management Systems 2025-2026 
>### Ανθίππη Φατσέα p3190209
---

Στόχος της εργασίας ήταν η δημιουργία ενός ολοκληρωμένου συστήματος διαχείρισης Events/Meetings, το οποίο να υποστηρίζει πολλαπλούς χρήστες σε πραγματικό χρόνο. Οι βασικές απαιτήσεις περιλάμβαναν:
- Δημιουργία και διαχείριση κύκλου ζωής των events (Μελλοντικά, Ενεργά, Ληγμένα).
- Σύστημα πρόσβασης (Check-in/Check-out) με υποστήριξη ιδιωτικών events (λίστες προσκεκλημένων).
- Ενσωματωμένο Live Chat για κάθε event ξεχωριστά.
- Γεωγραφική αναζήτηση κοντινών events βάσει συντεταγμένων (Latitude/Longitude).
> Βασικός Περιορισμός: Αποκλειστική χρήση ενός Key-Value Store για την αποθήκευση όλης της πληροφορίας, χωρίς καμία χρήση σχεσιακών βάσεων δεδομένων.

Για να καλύψουμε τις παραπάνω απαιτήσεις, σχεδιάσαμε μια σύγχρονη **Full-Stack** αρχιτεκτονική:
- **Διαχείριση Δεδομένων:** Χρησιμοποιήσαμε την **Redis** αξιοποιώντας στο έπακρο τις δομές δεδομένων της. Πιο συγκεκριμένα: *Hashes* για τις λεπτομέρειες των events, *Sets* για τα ενεργά events, *Sorted Sets* για τους συμμετέχοντες (με score το timestamp εισόδου) και *Lists* για το ιστορικό των μηνυμάτων του Chat.
- **Backend API:** Αναπτύξαμε ένα RESTful API με **Python και Flask**, το οποίο διαθέτει 13 διαφορετικά endpoints. Ενσωματώσαμε μαθηματικούς τύπους (Haversine) για τον υπολογισμό αποστάσεων και φτιάξαμε έναν **Background Scheduler** (με χρήση της βιβλιοθήκης `threading`) που ελέγχει διαρκώς ποια events πρέπει να ανοίξουν ή να κλείσουν βάσει του Unix χρόνου.
- **Frontend UI:** Αντί για παραδοσιακές στατικές σελίδες, κατασκευάσαμε μια **Single Page Application**. Χρησιμοποιήσαμε αποκλειστικά Vanilla JavaScript (Fetch API) για να επικοινωνούμε με το Backend ασύγχρονα, προσφέροντας μια άμεση, χωρίς-reloads εμπειρία χρήστη, με ενσωματωμένο Admin Panel.

---

### ΤΕΧΝΟΛΟΓΙΕΣ ΠΟΥ ΧΡΗΣΙΜΟΠΟΙΗΘΗΚΑΝ

**Backend & Λογική:**
- **Python 3.13.6** (Κύρια γλώσσα προγραμματισμού)
- **Flask** (Web Framework για τη δημιουργία των REST API Endpoints)
- **Threading** (Εγγενής βιβλιοθήκη Python για την παράλληλη εκτέλεση του Scheduler)

**Βάση Δεδομένων:**
- **Redis** (In-memory Key-Value Data Store)
- **redis-py** (Η βιβλιοθήκη διασύνδεσης της Python με τη Redis)
- **Docker** (Για την τοπική εκτέλεση του Redis server)

**Frontend:**
- **HTML5 & CSS3** (Δομή και styling, χρήση Flexbox για το layout)
- **Vanilla JavaScript** (Χειρισμός του DOM και ασύγχρονες κλήσεις δικτύου - AJAX/Fetch)

**Testing & Automation:**
- **Requests** (Βιβλιοθήκη Python για το API & Stress Testing)
- **Windows Batch Scripting** (Για την αυτοματοποίηση της εκκίνησης - One-click setup)

### ΑΡΧΙΤΕΚΤΟΝΙΚΟ ΔΙΑΓΡΑΜΜΑ

```mermaid
graph TD
    subgraph Frontend ["Client Side (Browser)"]
        UI["Single Page App<br>(HTML / CSS / JS)"]
    end

    subgraph Backend ["Server Side (Python)"]
        API["Flask API Server<br>(app.py & logic.py)"]
        SCHEDULER["Background Scheduler<br>(scheduler.py)"]
    end

    subgraph Database ["Data Store"]
        REDIS[("Redis Server<br>(Port: 6379)")]
    end

    UI <-->|"HTTP GET/POST JSON"| API
    API <-->|"Redis Commands (HGET, ZADD, RPUSH)"| REDIS
    SCHEDULER -->|"Διαρκής Έλεγχος (Cron-like)"| REDIS
```

### ΔΟΜΗ ΑΡΧΕΙΩΝ ΤΟΥ PROJECT:
```/
(root)
├── app.py                 
├── database.py            
├── logic.py               
├── scheduler.py           
├── create_test_data.py    
├── start_project.bat      
├── README.txt             
│
├── /static                
│   ├── script.js          
│   └── style.css          
│
├── /templates             
│   └── index.html         
│
└── /tests                 
    ├── test_endpoints.py  
    └── test_advanced.py
```

## ΠΡΟΑΠΑΙΤΟΥΜΕΝΑ:
1. Να είναι εγκατεστημένη η Python
2. Να είναι εγκατεστημένες οι βιβλιοθήκες: 
   pip install flask redis requests
3. Να τρέχει ένας τοπικός Redis Server στην προεπιλεγμένη θύρα `localhost:6379`.

### ΟΔΗΓΙΕΣ ΕΚΤΕΛΕΣΗΣ (Windows):
Απλά κάντε διπλό κλικ στο αρχείο "start_project.bat". 
Το script θα αναλάβει να:
- Καθαρίσει και να φορτώσει τα αρχικά δοκιμαστικά δεδομένα στη Redis.
- Ξεκινήσει το Flask API και τον Scheduler.
- Ανοίξει αυτόματα την Web Εφαρμογή στον browser `http://127.0.0.1:5000`.

### ΕΝΑΛΛΑΚΤΙΚΗ ΕΚΤΕΛΕΣΗ:
1. Τρέξτε: python create_test_data.py
2. Τρέξτε: python app.py
3. Ανοίξτε τον browser στο `http://127.0.0.1:5000`
---
### ΤΕΣΤ API Endpoints:
- Για να δείτε την επαλήθευση και των 13 endpoints που ζητήθηκαν, μπορείτε να τρέξετε το αυτόματο script δοκιμών:
```py
python tests/test_endpoints.py
```
- Για να δοκιμάσετε την αντοχή του συστήματος στον ταυτοχρονισμό, μπορείτε να τρέξετε το advanced script που προσομοιώνει 50 χρήστες οι οποίοι κάνουν check-in και στέλνουν μηνύματα ταυτόχρονα:
```py
python tests/test_advanced.py
```

### API ENDPOINTS
Η εφαρμογή εκθέτει τα παρακάτω RESTful endpoints για την επικοινωνία με το Frontend:

| Μέθοδος | Endpoint | Παράμετροι (JSON Body ή URL Args) | Περιγραφή |
| :--- | :--- | :--- | :--- |
| **GET** | `/get-events` | - | Επιστρέφει λίστα με τα ID των ενεργών Events. |
| **POST** | `/start-event` | `{"event-id": "..."}` | Εκκινεί χειροκίνητα ένα Event (Admin). |
| **POST** | `/stop-event` | `{"event-id": "..."}` | Σταματάει χειροκίνητα ένα Event (Admin). |
| **GET** | `/find-events` | `?x=lat&y=long` | Βρίσκει κοντινά Events με βάση τις συντεταγμένες (Haversine). |
| **POST** | `/checkin` | `{"email": "...", "event-id": "..."}` | Εισάγει έναν χρήστη στο Event (ελέγχει λίστες προσκεκλημένων). |
| **POST** | `/checkout` | `{"email": "...", "event-id": "..."}` | Αφαιρεί τον χρήστη από το Event. |
| **GET** | `/get-participants` | `?event-id=...` | Επιστρέφει τη λίστα των συμμετεχόντων και την ώρα εισόδου τους. |
| **GET** | `/num-participants` | `?event-id=...` | Επιστρέφει τον συνολικό αριθμό online χρηστών στο Event. |
| **POST** | `/checkin-byadmin` | `{"email": "...", "event-id": "..."}` | Λειτουργία Admin για Check-in χρηστών. |
| **POST** | `/checkout-byadmin`| `{"email": "...", "event-id": "..."}` | Λειτουργία Admin για Check-out χρηστών. |
| **POST** | `/post-to-chat` | `{"email": "...", "event-id": "...", "text": "..."}` | Στέλνει ένα νέο μήνυμα στο Chat του Event. |
| **GET** | `/get-posts` | `?event-id=...` | Φέρνει όλο το ιστορικό μηνυμάτων ενός Event. |
| **GET** | `/get-user-posts` | `?email=...` | Φέρνει το ιστορικό μηνυμάτων ενός συγκεκριμένου χρήστη. |
