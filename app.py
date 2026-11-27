from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# यहाँ अपने टोकन्स डालें
TELEGRAM_BOT_TOKEN = 'YOUR_TELEGRAM_BOT_TOKEN'
META_PIXEL_ID = 'YOUR_META_PIXEL_ID'
META_ACCESS_TOKEN = 'YOUR_META_ACCESS_TOKEN'

def send_meta_event(event_name, user_data=None):
    url = f"https://graph.facebook.com/v19.0/act_{META_PIXEL_ID}/events"
    payload = {
        "data": [
            {
                "event_name": event_name,
                "event_source_url": "https://yourlandingpage.com",
                "action_source": "website",
                "user_data": user_data if user_data else {}
            }
        ],
        "access_token": META_ACCESS_TOKEN
    }
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print("Error sending to Meta:", e)

@app.route('/telegram-webhook', methods=['POST'])
def webhook():
    update = request.get_json()
    
    if 'chat_member' in update:
        user = update['chat_member']['new_chat_member']['user']
        status = update['chat_member']['new_chat_member']['status']
        user_id = user['id']
        
        user_data = {
            "client_user_id": str(user_id)
        }

        if status in ['member', 'administrator', 'creator']:
            print(f"User {user_id} joined.")
            send_meta_event('Lead', user_data)
            
        elif status == 'left':
            print(f"User {user_id} left.")
            send_meta_event('Custom_UserLeft', user_data)

    return jsonify({"status": "ok"}), 200

if __name__ == '__main__':
    app.run(port=5000)