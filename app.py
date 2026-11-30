import asyncio
import io
import os
import edge_tts
from flask import Flask, request, send_file, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/', methods=['GET'])
def home():
    return jsonify({"status": "OK", "message": "My Custom Edge-TTS Server is Live!"})

@app.route('/v1/audio/speech', methods=['POST'])
def text_to_speech():
    data = request.get_json()
    if not data or 'input' not in data:
        return jsonify({"error": "No text input provided"}), 400

    text = data['input']
    voice = data.get('voice', 'my-MM-NilarNeural')
    speed = data.get('speed', 1.0)

    # Speed ကို +0% သို့မဟုတ် -10% ပုံစံပြောင်းခြင်း
    rate_percent = int((speed - 1.0) * 100)
    rate_str = f"{rate_percent:+d}%"

    async def generate_audio():
        communicate = edge_tts.Communicate(text, voice, rate=rate_str)
        audio_stream = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_stream.write(chunk["data"])
        audio_stream.seek(0)
        return audio_stream

    audio_data = asyncio.run(generate_audio())
    return send_file(audio_data, mimetype="audio/mpeg", as_attachment=False, download_name="speech.mp3")

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
