import os
import uuid
from flask import Flask, request, Response, send_file
import google.generativeai as genai
from gtts import gTTS
from dotenv import load_dotenv
from markupsafe import escape
import tempfile
load_dotenv()
API_KEY = os.getenv("api")
if not API_KEY:
    raise RuntimeError("Gemini key is empty")
genai.configure(api_key=API_KEY)
app = Flask(__name__)
AUDIO_DIR = tempfile.gettempdir()


@app.route('/', methods=['GET'])
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Text to Audio</title>
        <style>
            body {
                margin: 0;
                font-family: 'Segoe UI', sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
            }

            .card {
                background: white;
                width: 450px;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.2);
                text-align: center;
            }

            h2 {
                color: #5a3fc0;
                margin-bottom: 20px;
            }

            textarea {
                width: 100%;
                height: 120px;
                padding: 12px;
                border-radius: 10px;
                border: 1px solid #ccc;
                resize: none;
                font-size: 15px;
            }

            textarea:focus {
                outline: none;
                border-color: #667eea;
                box-shadow: 0 0 6px rgba(102,126,234,0.5);
            }

            button {
                margin-top: 20px;
                padding: 12px 25px;
                background: linear-gradient(135deg, #667eea, #764ba2);
                border: none;
                border-radius: 25px;
                color: white;
                font-size: 16px;
                cursor: pointer;
                transition: transform 0.2s, box-shadow 0.2s;
            }

            button:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(0,0,0,0.2);
            }
        </style>
    </head>
    <body>
        <div class="card">
            <h2>🎧 Text to Audio Converter</h2>
            <form action="/result" method="post">
                <textarea name="text" placeholder="Enter text here..." required></textarea>
                <br>
                <button type="submit">Convert to Audio</button>
            </form>
        </div>
    </body>
    </html>
    """


@app.route("/result", methods=["POST"])
def result():
    try:
        text = request.form.get("text", "").strip()
        if not text:
            return "No text provided", 400

        model = genai.GenerativeModel("gemini-flash-latest")
        response = model.generate_content(text)
        generated_text = response.text

        filename = f"{uuid.uuid4().hex}.mp3"
        filepath = os.path.join(AUDIO_DIR, filename)
        tts = gTTS(generated_text, lang="en")
        tts.save(filepath)

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Result</title>
            <style>
                body {{
                    margin: 0;
                    font-family: 'Segoe UI', sans-serif;
                    background: linear-gradient(135deg, #43cea2, #185a9d);
                    min-height: 100vh;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                }}

                .card {{
                    background: white;
                    width: 500px;
                    padding: 30px;
                    border-radius: 15px;
                    box-shadow: 0 20px 40px rgba(0,0,0,0.2);
                }}

                h2 {{
                    color: #185a9d;
                }}

                p {{
                    background: #f4f6ff;
                    padding: 15px;
                    border-radius: 10px;
                    max-height: 200px;
                    overflow-y: auto;
                }}

                audio {{
                    width: 100%;
                    margin-top: 15px;
                }}

                a {{
                    display: inline-block;
                    margin-top: 20px;
                    text-decoration: none;
                    color: white;
                    background: #185a9d;
                    padding: 10px 20px;
                    border-radius: 20px;
                }}

                a:hover {{
                    background: #123f6d;
                }}
            </style>
        </head>
        <body>
            <div class="card">
                <h2>📝 Generated Text</h2>
                <p>{escape(generated_text)}</p>

                <h2>🔊 Audio Output</h2>
                <audio controls>
                    <source src="/audio/{filename}" type="audio/mpeg">
                </audio>

                <a href="/">⬅ Back</a>
            </div>
        </body>
        </html>
        """
    except Exception as e:
        return f"Error: {str(e)}", 500


@app.route("/audio/<filename>")
def serve_audio(filename):
    if ".." in filename or not filename.endswith(".mp3"):
        return "File not found", 404
    filepath = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(filepath):
        return "File not found", 404
    return send_file(filepath, mimetype="audio/mpeg")


if __name__ == "__main__":
    app.run(debug=True)