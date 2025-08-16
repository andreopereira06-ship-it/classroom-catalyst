import os
import uuid
import json
from flask import Flask, request, jsonify, render_template, abort
from openai import OpenAI

# --- Configuration ---
# It's recommended to set this as an environment variable
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
if not OPENAI_API_KEY:
    raise ValueError("No OPENAI_API_KEY set for Flask application")

# Initialize OpenAI Client
client = OpenAI(api_key=OPENAI_API_KEY)

# --- Flask App Initialization ---
app = Flask(__name__)

# In-memory storage for generated sparks.
# For a production app, use a database like Redis or a persistent DB.
sparks_storage = {}

# --- Helper Functions ---

def generate_lecture_content(form_data):
    """Calls OpenAI GPT to generate the lecture spark module content."""
    grade_age_group = form_data.get('gradeAgeGroup')
    location = form_data.get('location')
    subject = form_data.get('classSubject')
    lecture_topic = form_data.get('lectureTopic')
    key_concept = form_data.get('keyConcept')
    cultural_context = form_data.get('culturalContext')

    master_prompt = f"""
    You are an expert university-level instructional designer from {location}.
    For a class of '{grade_age_group}', the professor is teaching '{subject}' with the lecture topic '{lecture_topic}' and wants to emphasize the key concept: '{key_concept}'.
    The students are '{cultural_context}'.

    Using today's context, generate a 5-minute 'Lecture Spark Module'.
    Provide the output as a single, minified JSON object with NO markdown formatting.

    The JSON object must have these exact keys:
    "RelatableAnalogy": A surprising and relatable analogy connecting the key concept to something the students would know.
    "InteractiveActivity": A short, engaging activity (like a quick debate, a poll, or a creative challenge) for the class.
    "VisualHookPrompt": A descriptive prompt for the DALL-E AI image generator to create a metaphorical image representing the concept.
    "CreativeQuestion": A personal reflection or creative question for students to discuss.
    """

    response = client.chat.completions.create(
        model="gpt-4o", # Or a cheaper model like gpt-3.5-turbo
        messages=[{"role": "user", "content": master_prompt}],
        response_format={"type": "json_object"} # Use JSON mode for reliable output
    )
    
    content = response.choices[0].message.content
    return json.loads(content)


def generate_image(prompt):
    """Calls DALL-E to generate an image and returns its public URL."""
    response = client.images.generate(
        model="dall-e-3", # Use dall-e-2 for a cheaper option
        prompt=prompt,
        n=1,
        size="1792x1024", # Widescreen aspect ratio, good for slide-like format
        quality="standard"
    )
    image_url = response.data[0].url
    return image_url

# --- Flask Routes ---

@app.route('/')
def index():
    """Renders the main input form page."""
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_module():
    """API endpoint to generate content and create a unique spark page."""
    try:
        form_data = request.get_json()
        if not form_data:
            return jsonify({"error": "Invalid input"}), 400

        # Step 1: Generate text content with GPT
        content = generate_lecture_content(form_data)
        
        # Step 2: Generate an image with DALL-E
        image_url = generate_image(content['VisualHookPrompt'])
        
        # Step 3: Combine content and store it
        spark_id = str(uuid.uuid4())
        sparks_storage[spark_id] = {
            "title": f"Lecture Spark: {form_data.get('lectureTopic')}",
            "analogy": content['RelatableAnalogy'],
            "activity": content['InteractiveActivity'],
            "question": content['CreativeQuestion'],
            "image_url": image_url
        }
        
        # Step 4: Return the URL to the new spark page
        spark_url = f"/spark/{spark_id}"
        return jsonify({'sparkUrl': spark_url})

    except Exception as e:
        app.logger.error(f"An error occurred: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/spark/<spark_id>')
def show_spark(spark_id):
    """Displays the generated spark page."""
    spark_data = sparks_storage.get(spark_id)
    if not spark_data:
        abort(404, description="Spark module not found.")
    return render_template('spark_page.html', spark=spark_data)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))