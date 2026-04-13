const BASE_URL = "http://127.0.0.1:5000";
let activeEventId = null;

function openTab(evt, tabName) {
    let i, tabcontent, tablinks;
    tabcontent = document.getElementsByClassName("tabcontent");
    for (i = 0; i < tabcontent.length; i++) {
        tabcontent[i].style.display = "none";
    }
    tablinks = document.getElementsByClassName("tablinks");
    for (i = 0; i < tablinks.length; i++) {
        tablinks[i].className = tablinks[i].className.replace(" active", "");
    }
    document.getElementById(tabName).style.display = "block";
    evt.currentTarget.className += " active";
}

window.onload = function() {
    fetchEvents();
}

function fetchEvents() {
    fetch(`${BASE_URL}/get-events`)
        .then(response => response.json())
        .then(data => {
            const select = document.getElementById('eventSelect');
            select.innerHTML = '';
            if(data.active_events.length === 0) {
                select.innerHTML = '<option value="">Δεν υπάρχουν ενεργά events</option>';
                return;
            }
            data.active_events.forEach(id => {
                select.innerHTML += `<option value="${id}">Event ID: ${id}</option>`;
            });
        });
}

function checkIn() {
    const email = document.getElementById('emailInput').value;
    const eventId = document.getElementById('eventSelect').value;
    const statusP = document.getElementById('checkinStatus');

    if (!email || !eventId) {
        statusP.innerText = "Συμπλήρωσε email και επίλεξε event.";
        return;
    }

    fetch(`${BASE_URL}/checkin`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ "email": email, "event-id": eventId })
    })
    .then(res => res.json())
    .then(data => {
        if(data.status === "ok") {
            statusP.innerText = "Επιτυχές Check-in";
            statusP.style.color = "green";
            activeEventId = eventId;
            document.getElementById('chatSection').style.display = "block";
            document.getElementById('currentEvent').innerText = eventId;
            loadChat(); 
            updateParticipantCount();
        } else {
            statusP.innerText = "Αποτυχία: " + data.message;
            statusP.style.color = "red";
            document.getElementById('chatSection').style.display = "none";
        }
    });
}

function checkOut() {
    const email = document.getElementById('emailInput').value;
    fetch(`${BASE_URL}/checkout`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ "email": email, "event-id": activeEventId })
    }).then(res => res.json()).then(data => {
        if(data.status === "ok") {
            document.getElementById('checkinStatus').innerText = "Βγήκατε επιτυχώς από το Event.";
            document.getElementById('checkinStatus').style.color = "#ff9800";
            document.getElementById('chatSection').style.display = "none";
            activeEventId = null;
        }
    });
}

function updateParticipantCount() {
    if(!activeEventId) return;
    fetch(`${BASE_URL}/num-participants?event-id=${activeEventId}`)
        .then(res => res.json())
        .then(data => {
            document.getElementById('participantCount').innerText = `${data.num_participants} άτομα online`;
        });
}

function loadChat() {
    if(!activeEventId) return;
    fetch(`${BASE_URL}/get-posts?event-id=${activeEventId}`)
        .then(res => res.json())
        .then(data => {
            const chatBox = document.getElementById('chatBox');
            chatBox.innerHTML = '';
            data.posts.forEach(post => {
                const date = new Date(post.timestamp * 1000).toLocaleTimeString('el-GR');
                chatBox.innerHTML += `
                    <div class="msg">
                        <span class="email">${post.email}</span> 
                        <span class="time">[${date}]</span><br>
                        ${post.text}
                    </div>`;
            });
            chatBox.scrollTop = chatBox.scrollHeight; 
            updateParticipantCount();
        });
}

function sendMessage() {
    const email = document.getElementById('emailInput').value;
    const text = document.getElementById('chatMessage').value;
    if(!text) return;
    fetch(`${BASE_URL}/post-to-chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ "email": email, "event-id": activeEventId, "text": text })
    }).then(res => res.json()).then(data => {
        if(data.status === "ok") {
            document.getElementById('chatMessage').value = ''; 
            loadChat(); 
        } else {
            alert("Σφάλμα: " + data.message);
        }
    });
}

function findNearbyEvents() {
    const lat = document.getElementById('latInput').value;
    const lon = document.getElementById('lonInput').value;
    const email = document.getElementById('emailInput').value;
    const resultsP = document.getElementById('geoResults');
    resultsP.innerText = "Αναζήτηση...";
    resultsP.style.color = "black";
    fetch(`${BASE_URL}/find-events?email=${email}&x=${lat}&y=${lon}`)
        .then(res => res.json())
        .then(data => {
            if (data.nearby_events.length > 0) {
                resultsP.innerText = "Βρέθηκαν τα εξής events: " + data.nearby_events.join(", ");
                resultsP.style.color = "green";
            } else {
                resultsP.innerText = "Δεν βρέθηκαν events σε αυτή την τοποθεσία.";
                resultsP.style.color = "red";
            }
        });
}

function startEvent() {
    const eventId = document.getElementById('adminEventId').value;
    const statusP = document.getElementById('adminStatus');
    fetch(`${BASE_URL}/start-event`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ "event-id": eventId })
    }).then(res => res.json()).then(data => {
        if(data.status === "ok") {
            statusP.innerText = "Το event " + eventId + " ξεκίνησε";
            statusP.style.color = "green";
            fetchEvents();
        } else {
            statusP.innerText = "Σφάλμα: " + data.message;
            statusP.style.color = "red";
        }
    });
}

function stopEvent() {
    const eventId = document.getElementById('adminEventId').value;
    const statusP = document.getElementById('adminStatus');
    fetch(`${BASE_URL}/stop-event`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ "event-id": eventId })
    }).then(res => res.json()).then(data => {
        if(data.status === "ok") {
            statusP.innerText = "Το event " + eventId + " σταμάτησε";
            statusP.style.color = "green";
            fetchEvents(); // Ανανεώνει το Dropdown του Χρήστη
        } else {
            statusP.innerText = "Σφάλμα: " + data.message;
            statusP.style.color = "red";
        }
    });
}