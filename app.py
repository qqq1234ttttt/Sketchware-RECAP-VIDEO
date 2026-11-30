import asyncio
import io
import os
import edge_tts
from flask import Flask, request, send_file, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# အသံ ၄ မျိုး သတ်မှတ်ချက် (လူကြီး ၂ မျိုး + ကလေး ၂ မျိုး)
VOICE_PRESETS = {
    "adult_man": {
        "voice": "my-MM-ThihaNeural",
        "pitch": "+0Hz",
        "rate_offset": 0
    },
    "adult_woman": {
        "voice": "my-MM-NilarNeural",
        "pitch": "+0Hz",
        "rate_offset": 0
    },
    "child_boy": {
        "voice": "my-MM-ThihaNeural",
        "pitch": "+35Hz",
        "rate_offset": 5
    },
    "child_girl": {
        "voice": "my-MM-NilarNeural",
        "pitch": "+30Hz",
        "rate_offset": 5
    }
}

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status": "OK",
        "message": "My Custom Edge-TTS Server is Live!",
        "available_voices": list(VOICE_PRESETS.keys())
    })

@app.route('/v1/audio/speech', methods=['POST'])
def text_to_speech():
    data = request.get_json()
    if not data or 'input' not in data:
        return jsonify({"error": "No text input provided"}), 400

    text = data['input']
    requested_voice = data.get('voice', 'adult_woman')
    speed = float(data.get('speed', 1.0))

    # ရွေးချယ်လိုက်သော အသံအမျိုးအစားကို စစ်ဆေးခြင်း
    if requested_voice in VOICE_PRESETS:
        preset = VOICE_PRESETS[requested_voice]
        voice_name = preset["voice"]
        pitch_str = preset["pitch"]
        rate_offset = preset["rate_offset"]
    else:
        # တခြား Edge-TTS voice နာမည် တိုက်ရိုက်ထည့်လာပါက လက်ခံပေးခြင်း
        voice_name = requested_voice
        pitch_str = "+0Hz"
        rate_offset = 0

    # စကားပြောနှုန်း (Rate) တွက်ချက်ခြင်း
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
