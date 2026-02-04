import os
import uuid
from flask import Flask, request, Response, send_file
import google.generativeai as genai
from gtts import gTTS
from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv("api")
if not API_KEY:
    raise RuntimeError("Gemini key is empty")
genai.configure(api_key=API_KEY)
app = Flask(__name__)
# ---------------------------
# GET → Show text input form
# ---------------------------
@app.route("/", methods=["GET"])
def text_form():
    return """
    <html>
        <body>
            <h2>TEXT → AUDIO</h2>
            <form action="/result" method="post">
                <textarea name="text" rows="5" cols="50" required></textarea><br><br>
                <input type="submit" value="Generate Audio">
            </form>
        </body>
    </html>
    """


# ---------------------------
# POST → Process text
# ---------------------------
@app.route("/result", methods=["POST"])
def result():
    text = request.form.get("text")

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
            <p>{generated_text}</p>

            <h2>Audio Output</h2>
            <audio controls>
                <source src="/audio/{filename}" type="audio/mpeg">
            </audio>

            <br><br>
            <a href="/">Back</a>
        </body>
    </html>
    """


# ---------------------------
# Serve audio file
# ---------------------------
@app.route("/audio/<filename>")
def serve_audio(filename):
    return send_file(filename, mimetype="audio/mpeg")


if __name__ == "__main__":
    app.run(debug=True)