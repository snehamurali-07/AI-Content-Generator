# app.py

import os
from flask import Flask, render_template, request
from google import genai
from dotenv import load_dotenv
from markupsafe import Markup  # Used to safely render Markdown content as HTML

# Load environment variables from .env file
load_dotenv()

# --- Initialization ---
app = Flask(__name__)

# Initialize the Gemini Client. 
# It automatically looks for the GEMINI_API_KEY environment variable.
try:
    client = genai.Client()
    # Test for the API key availability (optional, but good practice)
    if not os.environ.get("GEMINI_API_KEY"):
        raise ValueError("GEMINI_API_KEY not found in environment variables.")
except Exception as e:
    print(f"Error initializing Gemini Client: {e}")
    # Consider stopping the app or setting a flag if the API key is critical
    client = None

# --- Application Routes ---

@app.route('/', methods=['GET', 'POST'])
def index():
    """Handles both viewing the form (GET) and submitting the data (POST)."""
    generated_text = None
    
    if request.method == 'POST':
        # 1. Get user input from the form
        topic = request.form.get('topic')
        content_type = request.form.get('content_type')
        platform = request.form.get('platform', '')  # Only relevant for social posts
        tone = request.form.get('tone', '')          # Only relevant for social posts
        
        # 2. Check for required input
        if not client:
            generated_text = "ERROR: Gemini API is not configured. Please check your .env file."
        elif not topic:
            generated_text = "ERROR: Please provide a topic."
        else:
            # 3. Construct the API Prompt
            prompt = construct_prompt(topic, content_type, platform, tone)
            
            # 4. Call Gemini API
            try:
                response = client.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=prompt,
                )
                
                # Use Markup to safely render Markdown from the API response in HTML
                generated_text = Markup(response.text)
                
            except Exception as e:
                # Catch API-specific errors (rate limits, invalid requests, etc.)
                generated_text = f"An API error occurred: {e}"

    # Render the template, passing the result for display
    return render_template('index.html', generated_text=generated_text)


def construct_prompt(topic, content_type, platform, tone):
    """Generates the appropriate prompt for the Gemini API based on user choices."""
    if content_type == 'blog_outline':
        # System instruction to enforce a structured, detailed outline
        return (
            f"You are a professional content strategist. Generate a comprehensive, SEO-friendly "
            f"blog post outline for the topic: '{topic}'. The output must use Markdown headings "
            f"(\\#\# for H2, \#\#\# for H3) and include an Introduction, 3-5 main sections, "
            f"and a Conclusion/CTA section."
        )
    
    elif content_type == 'social_post':
        # Prompt for a concise social media post
        return (
            f"Write a short, engaging social media post for **{platform}** about: '{topic}'. "
            f"Use a **{tone}** tone. The post must include relevant hashtags and a call-to-action (CTA). "
            f"Keep the post under 280 characters for Twitter, and slightly longer for LinkedIn/Instagram."
        )
        
    return "ERROR: Invalid content type selected."


# --- Run the Application ---
if __name__ == '__main__':
    # Flask will look for templates in the 'templates' folder automatically
    app.run(debug=True)