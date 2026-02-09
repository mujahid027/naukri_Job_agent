import google.generativeai as genai
import config

genai.configure(api_key=config.GEMINI_API_KEY)
# Using gemini-1.5-flash as it is the most efficient. 
# If this fails, consider checking model availability in your region.
try:
    model = genai.GenerativeModel('gemini-1.5-flash')
except Exception as e:
    print(f"Error initializing Gemini model: {e}")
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

def answer_screening_questions(questions, context):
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
    response = model.generate_content(prompt)
    return response.text
