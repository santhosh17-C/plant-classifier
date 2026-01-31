from flask import Flask, render_template, request
import google.generativeai as genai
from dotenv import load_dotenv
import os
import re

# Load .env and configure API
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Init model
model = genai.GenerativeModel("gemini-1.5-flash")

# Flask app
app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def classify():
    result = []
    if request.method == "POST":
        image = request.files["image"]
        if image:
            image_bytes = image.read()
            prompt = (
                "Identify the species of the given plant or insect and give exactly 3 short and crisp bullet points "
                "as fun facts (each under 25 words). Keep it minimal and direct."
            )
            response = model.generate_content([
                prompt,
                {"mime_type": "image/jpeg", "data": image_bytes}
            ])
            text = response.text.strip()

            # Clean and split points using regex
            lines = re.findall(r"[-•*]\s*(.+?)(?=\n|$)", text)
            if not lines:
                # fallback if model returns plain lines
                lines = text.split("\n")
            result = [line.strip() for line in lines if line.strip()]
    return render_template("index.html", result=result)

if __name__ == "__main__":
    app.run(debug=True)
