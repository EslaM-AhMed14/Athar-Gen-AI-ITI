from google import genai
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel
from typing  import List
import os

load_dotenv()

# --- Pricing Data for Gemini (from your document) ---
PRICING = {
    "gemini-3.5-flash-lite": {"input": 0.30, "output": 2.50},
    "gemini-3.8-flash": {"input": 0.75, "output": 3.75},
    "gemini-3.1-flash-lite": {"input": 0.25, "output": 1.50}
}
def calculate_and_print(model: str, input_tokens: int, output_tokens: int, text: str):
    """Helper function to format output and calculate cost exactly as the doc requires."""
    total_tokens = input_tokens + output_tokens
    
    # Formula from doc: (input_tokens * input_price + output_tokens * output_price) / 1,000,000
    pricing = PRICING.get(model, {"input": 0, "output": 0})
    cost = ((input_tokens * pricing["input"]) + (output_tokens * pricing["output"])) / 1_000_000
    
    print("\n--- Output ---")
    print(text.strip())
    print("\n--- Usage & Cost ---")
    print(f"Model:          {model}")
    print(f"Input tokens:   {input_tokens}")
    print(f"Output tokens:  {output_tokens}")
    print(f"Total tokens:   {total_tokens}")
    print(f"Estimated cost: ${cost:.6f} (about ${cost*1000:.4f} per 1,000 calls)")



# Using Native Google GenAI SDK

class AtharGenAIClient:
    def __init__(self):
        # Automatically uses GEMINI_API_KEY from .env
        self.client = genai.Client()

    def generate(self, prompt: str, model: str):
        response = self.client.models.generate_content(
            model=model,
            contents=prompt
        )
        
        # Extract usage data
        text = response.text
        input_tokens = response.usage_metadata.prompt_token_count
        output_tokens = response.usage_metadata.candidates_token_count
        
        calculate_and_print(model, input_tokens, output_tokens, text)



# Using OpenAI SDK (pointing to Gemini)
class AtharOpenAIClient:
    def __init__(self):
        # We use the OpenAI library but point the base_url to Google's servers
        self.client = OpenAI(
            api_key=os.getenv("GEMINI_API_KEY"), 
            base_url=os.getenv("BASE_URL")
        )

    def generate(self, system_prompt: str, user_prompt: str, model: str):
        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )
        
       # Extract usage data
        text = response.choices[0].message.content
        input_tokens = response.usage.prompt_tokens
        output_tokens = response.usage.completion_tokens
        
        calculate_and_print(model, input_tokens, output_tokens, text)



class StudentData(BaseModel):
    StudentName: str
    StudentID: str
    StudentGrade: int
    Percentage: float
    passed: bool

class StudentList(BaseModel):
    students: List[StudentData]


class APICallWithPydantic:
    def __init__(self):
        self.client = genai.Client()

    def generate(self, prompt: str, model: str):
    
        response = self.client.interactions.create(
            model=model,
            input=prompt,
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": StudentList.model_json_schema() 
            },
        )
        
        try:
            parsed_data = StudentList.model_validate_json(response.output_text)
            return parsed_data
        except Exception as e:
            print(f"Error parsing JSON: {e}")
            print(f"Raw output: {response.output_text}")
            return None


if __name__ == "__main__":
    # Prompts
    system_msg = "You are a helpful IT teaching assistant. Keep answers very brief."
    user_msg = "Explain how AI works in a few words."
    
    # Models to test
    model_1 = "gemini-3.1-flash-lite"
    model_2 = "gemini-3.5-flash-lite"
    Model_3 = "gemini-3.8-flash"

    print("========================================")
    print("1. Testing Native GenAI Client (Comparison)")
    print("========================================")
    genai_client = AtharGenAIClient()
    
    print(f"\n---> Comparing Model 1: {model_1} <---")
    combined_prompt = f"System: {system_msg}\nUser: {user_msg}"
    try:  
        genai_client.generate(combined_prompt, model_1)
    except Exception as e:
        print(f"GenAI Error: {e}")

    print(f"\n---> Comparing Model 2: {model_2} <---")
    try:
        genai_client.generate(combined_prompt, model_2)
    except Exception as e:
        print(f"GenAI Error: {e}")

    print("\n========================================")
    print("2. Testing OpenAI Client (Pointing to Gemini)")
    print("========================================")
    try:
        openai_client = AtharOpenAIClient()
        openai_client.generate(system_msg, user_msg, model_1)
    except Exception as e:
        print(f"OpenAI Error: {e}")

    print("\n========================================")
    print("3. Testing Pydantic Model Validation")
    print("========================================")
    pydantic_client = APICallWithPydantic()

    prompt_text = """
    Here is a list of students and their grades:
    - Ali, ID: 101, Grade: 75
    - Sara, ID: 102, Grade: 45
    - Omar, ID: 103, Grade: 90
    - Mona, ID: 104, Grade: 58

    For each student, calculate their percentage (assuming the max grade is 100).
    Then, determine if they passed. The passing grade is 60 or above.
    Return the result as a JSON list of students.
    """

    api = APICallWithPydantic()
    result = api.generate(prompt_text, model_2)

    if result:
        print("\n--- Parsed Data ---")
        for student in result.students:
            print(f"Name: {student.StudentName} | ID: {student.StudentID} | Grade: {student.StudentGrade} | Percentage: {student.Percentage}% | Passed: {student.passed}")