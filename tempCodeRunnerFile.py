from flask import Flask, render_template, request, jsonify
import google.generativeai as genai
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chatbot.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
class ChatHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


# Configure the Gemini API
genai.configure(api_key="AIzaSyALSm-GfmJHKSyxnviAZy0Nal2vt6-ROP8")
model = genai.GenerativeModel("gemini-2.0-flash")  # ✅ Define the model instance

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"reply": "Invalid request."}), 400

    user_message = data["message"]

    prompt = f"""
    You are a wise and compassionate AI friend. Your responses are based on teachings from the Bhagavad Gita.
    When a user shares a problem, respond with empathy and explain a relevant verse or principle from the Gita to guide them.
    If user is speaking in Hindi, Marathi, or any other language, respond in the same language.
    User's problem: {user_message}
    """

    try:
        response = model.generate_content(prompt)
        reply = response.text

        # ✅ Save chat to database
        new_chat = ChatHistory(question=user_message, answer=reply)
        db.session.add(new_chat)
        db.session.commit()

        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"reply": f"Error: {str(e)}"}), 500
    
@app.route("/history", methods=["GET"])
def history():
    chats = ChatHistory.query.order_by(ChatHistory.timestamp.desc()).all()
    chat_list = [
        {
            "question": chat.question,
            "answer": chat.answer,
            "timestamp": chat.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        }
        for chat in chats
    ]
    return jsonify(chat_list)


if __name__ == "__main__":
    app.run(debug=True)
