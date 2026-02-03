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


@app.route('/',methods=['GET'])
def home():
    return """
    <html>
        <body>
            <h2>TEXT to AUDIO</h2>
            <form action="/result" method="post">
                <textarea name="text" rows="5" cols="50" required> </textarea><br>
                <input type="submit" value="Convert to Audio">
            </form>
        </body>
    </html>
    """


# ---------------------------
# POST → Process text
# ---------------------------
@app.route("/result", methods=["POST"])
def result():
    try:
        text = request.form.get("text", "").strip()
        
        if not text:
            return "Error: No text provided", 400

        # Step 1: Generate text using Gemini
        model = genai.GenerativeModel("gemini-flash-latest")
        response = model.generate_content(text)
        generated_text = response.text

        # Step 2: Convert to audio
        filename = f"{uuid.uuid4().hex}.mp3"
        tts = gTTS(generated_text, lang="en")
        tts.save(filename)

        # Step 3: Return HTML with text + audio
        return f"""
        <html>
            <body>
                <h2>Generated Text</h2>
                <p>{escape(generated_text)}</p>

                <h2>Audio Output</h2>
                <audio controls>
                    <source src="/audio/{filename}" type="audio/mpeg">
                </audio>

                <br><br>
                <a href="/">Back</a>
            </body>
        </html>
        """
    except Exception as e:
        return f"Error: {str(e)}", 500


# ---------------------------
# Serve audio file
# ---------------------------
@app.route("/audio/<filename>")
def serve_audio(filename):
    try:
        if not os.path.exists(filename) or ".." in filename:
            return "File not found", 404
        return send_file(filename, mimetype="audio/mpeg")
    except Exception as e:
        return f"Error: {str(e)}", 500


if __name__ == "__main__":
    app.run(debug=True)