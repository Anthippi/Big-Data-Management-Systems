from flask import Flask, request, jsonify, render_template
import threading
from database import db
import logic
from scheduler import run_scheduler
import json

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/get-events', methods=['GET'])
def get_events():
    return jsonify({"active_events": list(db.smembers("active_events"))}), 200

@app.route('/start-event', methods=['POST'])
def start_event():
    success, msg = logic.handle_start_event(str(request.json.get('event-id')))
    return jsonify({"status": "ok"} if success else {"status": "nok", "message": msg}), 200 if success else 400

@app.route('/stop-event', methods=['POST'])
def stop_event():
    success, msg = logic.handle_stop_event(str(request.json.get('event-id')))
    return jsonify({"status": "ok"} if success else {"status": "nok", "message": msg}), 200 if success else 400

@app.route('/find-events', methods=['GET'])
def find_events():
    x, y = float(request.args.get('x', 0)), float(request.args.get('y', 0))
    return jsonify({"nearby_events": logic.find_nearby_events(x, y)}), 200

@app.route('/checkin', methods=['POST'])
def checkin():
    data = request.json
    success, msg = logic.handle_checkin(data.get('email'), str(data.get('event-id')))
    return jsonify({"status": "ok"} if success else {"status": "nok", "message": msg}), 200 if success else 403

@app.route('/checkout', methods=['POST'])
def checkout():
    data = request.json
    logic.handle_checkout(data.get('email'), str(data.get('event-id')))
    return jsonify({"status": "ok"}), 200

@app.route('/get-participants', methods=['GET'])
def get_participants():
    participants = db.zrange(f"event:{request.args.get('event-id')}:participants", 0, -1, withscores=True)
    return jsonify({"participants": participants}), 200

@app.route('/num-participants', methods=['GET'])
def num_participants():
    count = db.zcard(f"event:{request.args.get('event-id')}:participants")
    return jsonify({"num_participants": count}), 200

@app.route('/checkin-byadmin', methods=['POST'])
def checkin_byadmin(): return checkin() 

@app.route('/checkout-byadmin', methods=['POST'])
def checkout_byadmin(): return checkout()

@app.route('/post-to-chat', methods=['POST'])
def post_to_chat():
    data = request.json
    success, msg = logic.handle_post_to_chat(data.get('email'), str(data.get('event-id')), data.get('text'))
    return jsonify({"status": "ok"} if success else {"status": "nok", "message": msg}), 200 if success else 403

@app.route('/get-posts', methods=['GET'])
def get_posts():
    posts = [json.loads(p) for p in db.lrange(f"event:{request.args.get('event-id')}:chat", 0, -1)]
    return jsonify({"posts": posts}), 200

@app.route('/get-user-posts', methods=['GET'])
def get_user_posts():
    return jsonify({"posts": logic.get_user_posts_logic(request.args.get('email'))}), 200

if __name__ == '__main__':
    threading.Thread(target=run_scheduler, daemon=True).start()
    app.run(debug=True, port=5000)
