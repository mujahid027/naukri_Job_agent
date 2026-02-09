import google.generativeai as genai
import config

genai.configure(api_key=config.GEMINI_API_KEY)
# Known stable models: 'gemini-1.5-flash', 'gemini-1.5-pro'
MODEL_NAME = 'gemini-1.5-flash'

try:
    model = genai.GenerativeModel(MODEL_NAME)
    print(f"Initialized Gemini model: {MODEL_NAME}")
except Exception as e:
    print(f"Error initializing Gemini model {MODEL_NAME}: {e}")
    model = None

def analyze_job(description):
    if not model:
        return "Suitability: Yes (Model not initialized - defaulting to Yes for testing)"
    
    prompt = f"""
    Analyze the following job description and provide a summary of key skills required.
    Decide if this job is suitable for someone with {config.EXPERIENCE} years of experience in {config.KEYWORDS}.
    
    Job Description:
    {description}
    
    Response format:
    Suitability: [Yes/No]
    Skills: [List of key skills]
    Reason: [Short reason]
    """
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API call failed: {e}")
        return "Suitability: Yes (API Error - defaulting to Yes)"

def get_form_answers(page_text, user_context):
    if not model:
        return "{}"
        
    prompt = f"""
    You are an AI assistant helping a user apply for a job.
    Below is the text from a job application form on Naukri.com.
    Based on the user's context, provide a JSON object where keys are the field labels (or question texts) and values are the appropriate short answers.
    
    User Context:
    {user_context}
    
    Form Text:
    {page_text[:4000]}
    
    Return ONLY a valid JSON object. Do not include any other text.
    Example: 
    {{
        "Expected Salary": "6 LPA",
        "Notice Period": "Immediate",
        "Total Experience": "{config.EXPERIENCE} years"
    }}
    """
    try:
        response = model.generate_content(prompt)
        # Clean up the response to ensure it's valid JSON
        text = response.text.replace("```json", "").replace("```", "").strip()
        return text
    except Exception as e:
        print(f"Gemini API call failed for questionnaire: {e}")
        return "{}"

def answer_screening_questions(questions, context):
    # This is an older version, kept for compatibility if needed elsewhere
    prompt = f"""
    You are applying for a job. Based on the following context, provide short, professional answers for the screening questions.
    
    Context:
    {context}
    
    Questions:
    {questions}
    
    Response format:
    Question: [Question]
    Answer: [Your Answer]
    """
    if not model: return "Answer: [Default]"
    response = model.generate_content(prompt)
    return response.text
