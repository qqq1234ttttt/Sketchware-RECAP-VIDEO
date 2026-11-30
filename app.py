import asyncio
import io
import os
import edge_tts
from flask import Flask, request, send_file, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# တစ်ခုနှင့်တစ်ခု လုံးဝမတူသော မြန်မာအသံ ၁၀ မျိုး
VOICE_PRESETS = {
    "woman_normal": {
        "voice": "my-MM-NilarNeural",
        "pitch": "+0Hz",
        "rate_offset": 0
    },
    "man_normal": {
        "voice": "my-MM-ThihaNeural",
        "pitch": "+0Hz",
        "rate_offset": 0
    },
    "girl_child": {
        "voice": "my-MM-NilarNeural",
        "pitch": "+85Hz",
        "rate_offset": 12
    },
    "boy_child": {
        "voice": "my-MM-ThihaNeural",
        "pitch": "+95Hz",
        "rate_offset": 12
    },
    "girl_teen": {
        "voice": "my-MM-NilarNeural",
        "pitch": "+45Hz",
        "rate_offset": 6
    },
    "boy_teen": {
        "voice": "my-MM-ThihaNeural",
        "pitch": "+50Hz",
        "rate_offset": 6
    },
    "woman_deep": {
        "voice": "my-MM-NilarNeural",
        "pitch": "-25Hz",
        "rate_offset": -5
    },
    "man_deep": {
        "voice": "my-MM-ThihaNeural",
        "pitch": "-35Hz",
        "rate_offset": -6
    },
    "grandma": {
        "voice": "my-MM-NilarNeural",
        "pitch": "-45Hz",
        "rate_offset": -15
    },
    "grandpa": {
        "voice": "my-MM-ThihaNeural",
        "pitch": "-55Hz",
        "rate_offset": -15
    }
}

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status": "OK",
        "message": "My Custom Edge-TTS Server (10 Voices) is Live!",
        "available_voices": list(VOICE_PRESETS.keys())
    })

@app.route('/v1/audio/speech', methods=['POST'])
def text_to_speech():
    data = request.get_json()
    if not data or 'input' not in data:
        return jsonify({"error": "No text input provided"}), 400

    text = data['input']
    requested_voice = data.get('voice', 'woman_normal')
    speed = float(data.get('speed', 1.0))

    if requested_voice in VOICE_PRESETS:
        preset = VOICE_PRESETS[requested_voice]
        voice_name = preset["voice"]
        pitch_str = preset["pitch"]
        rate_offset = preset["rate_offset"]
    else:
        voice_name = requested_voice
        pitch_str = "+0Hz"
        rate_offset = 0

    rate_percent = int((speed - 1.0) * 100) + rate_offset
    rate_str = f"{rate_percent:+d}%"

    async def generate_audio():
        communicate = edge_tts.Communicate(
            text,
            voice_name,
            rate=rate_str,
            pitch=pitch_str
        )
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
