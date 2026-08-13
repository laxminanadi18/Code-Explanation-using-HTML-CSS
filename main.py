
from flask import Flask, render_template, request, redirect, url_for, session
from openai import OpenAI
from dotenv import load_dotenv
import os

# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

# ==========================================
# FLASK APP
# ==========================================

app = Flask(__name__)
app.secret_key = "code-explainer-secret-key"

# ==========================================
# OPENROUTER CLIENT
# ==========================================

api_key = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)


# ==========================================
# LOGIN
# ==========================================

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username and password:

            session["username"] = username

            return redirect(url_for("home"))

        return render_template(
            "login.html",
            error="Please enter username and password."
        )

    return render_template("login.html")


# ==========================================
# HOME
# ==========================================

@app.route("/home")
def home():

    if "username" not in session:
        return redirect(url_for("login"))

    return render_template(
        "home.html",
        username=session["username"]
    )


# ==========================================
# CODE EXPLAINER
# ==========================================

@app.route("/explainer", methods=["GET", "POST"])
def explainer():

    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        code = request.form.get("code", "").strip()
        language = request.form.get("language", "Python")

        # Check code
        if not code:

            return render_template(
                "explainer.html",
                error="Please enter some code."
            )

        # Check API key
        if not api_key:

            return render_template(
                "explainer.html",
                error="OPENROUTER_API_KEY is missing."
            )

        try:

            # ==========================================
            # AI PROMPT
            # ==========================================

            prompt = f"""
You are a friendly Code Explainer AI.

Explain the following {language} code
in very simple English for a non-technical beginner.

Give the answer in this format:

1. What this code does
2. Line-by-line explanation
3. Important concepts
4. Expected output
5. Simple summary

Do not make the explanation too complicated.

CODE:

{code}
"""

            # ==========================================
            # CALL OPENROUTER
            # ==========================================

            response = client.chat.completions.create(

                model="openai/gpt-4o-mini",

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a helpful and beginner-friendly "
                            "programming code explanation assistant."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0.3
            )

            # ==========================================
            # GET AI RESPONSE
            # ==========================================

            explanation = response.choices[0].message.content

            # ==========================================
            # SHOW RESULT PAGE
            # ==========================================

            return render_template(
                "result.html",
                code=code,
                language=language,
                explanation=explanation
            )

        except Exception as e:

            return render_template(
                "explainer.html",
                error=f"AI Error: {str(e)}"
            )

    return render_template("explainer.html")


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# ==========================================
# RUN APP
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)
