import os
import warnings
warnings.filterwarnings("ignore")
import json
import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv
import google.generativeai as genai
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

# Load environment variables
load_dotenv(dotenv_path="secrets/.env")

# --- Configuration ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GOOGLE_SHEETS_CREDENTIALS_FILE = "secrets/keys.json"
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID") 

# Constants
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
TRANSCRIPTS_DIR = "transcripts"
PROCESSED_DIR = "transcripts/processed"

def configure_gemini():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found in secrets/.env")
    genai.configure(api_key=GEMINI_API_KEY)

def get_sheets_service():
    """Authenticates with Google Sheets using Service Account."""
    if not os.path.exists(GOOGLE_SHEETS_CREDENTIALS_FILE):
        raise FileNotFoundError(f"Credentials file not found at {GOOGLE_SHEETS_CREDENTIALS_FILE}")
    
    creds = Credentials.from_service_account_file(
        GOOGLE_SHEETS_CREDENTIALS_FILE, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    return service

def read_transcript(file_path: str) -> str:
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def extract_tasks_from_transcript(transcript_text: str) -> List[Dict[str, Any]]:
    """
    Uses Google Gemini to parse the transcript and extract tasks.
    Returns a list of dictionaries representing rows.
    """
    
    # Configure the model
    model = genai.GenerativeModel('gemini-2.0-flash')

    prompt = f"""
    You are a highly efficient personal assistant. Your job is to analyze meeting transcripts and extract actionable tasks.
    
    TRANSCRIPT:
    {transcript_text}

    INSTRUCTIONS:
    Extract the following fields for each task found in the transcript:
    1. Task Category (e.g., Marketing, Development, Hiring, Admin, etc.)
    2. Task Description (Clear, actionable summary)
    3. Discussion Date (Use "Today" if not specified, or the specific date mentioned)
    4. Expected Completion Date (If mentioned, otherwise leave blank)
    5. Task Owner Name (Who is responsible?)
    6. Other Relevant Remarks (Context, dependencies, etc.)
    
    If something is not explicitly discussed, leave the field as an empty string.
    
    OUTPUT FORMAT:
    Return the output strictly as a JSON list of objects. Do not include markdown code blocks (```json).
    Example:
    [
        {{
            "category": "Development",
            "description": "Fix the login bug on staging",
            "discussion_date": "2023-10-27",
            "due_date": "2023-10-30",
            "owner": "Abhishek",
            "remarks": "Blocking the QA team"
        }}
    ]
    """

    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        
        content = response.text
        data = json.loads(content)
        
        # Handle cases where the JSON might be wrapped
        if isinstance(data, dict):
            # If the model returned {"tasks": [...]}, try to find the list
            for key in data:
                if isinstance(data[key], list):
                    return data[key]
            # If it's just a single object (rare but possible if only 1 task), wrap it
            return [data]
        elif isinstance(data, list):
            return data
            
        print("Warning: Unexpected JSON structure from AI.")
        return []
        
    except Exception as e:
        print(f"Error calling Gemini: {e}")
        return []

def append_to_sheet(service, spreadsheet_id, tasks: List[Dict[str, Any]]):
    """Appends the list of tasks to the Google Sheet."""
    
    values = []
    
    for task in tasks:
        row = [
            "", # Sr No (Placeholder)
            task.get("category", ""),
            task.get("description", ""),
            task.get("discussion_date", ""),
            task.get("due_date", ""),
            task.get("owner", ""),
            task.get("remarks", "")
        ]
        values.append(row)

    body = {
        'values': values
    }

    result = service.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id,
        range="Sheet1!A2", 
        valueInputOption="USER_ENTERED",
        body=body
    ).execute()

    print(f"{result.get('updates').get('updatedCells')} cells appended.")

def main():
    print("--- Meeting Task Extractor (Gemini Edition) ---")
    
    # 1. Setup
    try:
        configure_gemini()
        sheets_service = get_sheets_service()
    except Exception as e:
        print(f"Setup Error: {e}")
        print("Please check your secrets/.env and secrets/keys.json files.")
        return

    # 2. Look for files
    if not os.path.exists(TRANSCRIPTS_DIR):
        os.makedirs(TRANSCRIPTS_DIR)
        
    files = [f for f in os.listdir(TRANSCRIPTS_DIR) if f.endswith(".txt")]
    if not files:
        print(f"No .txt files found in {TRANSCRIPTS_DIR}. Please add a transcript file.")
        return

    print(f"Found {len(files)} transcript(s). Processing...")

    for filename in files:
        file_path = os.path.join(TRANSCRIPTS_DIR, filename)
        print(f"Processing: {filename}")
        
        # 3. Read & Extract
        transcript_text = read_transcript(file_path)
        tasks = extract_tasks_from_transcript(transcript_text)
        
        if not tasks:
            print(f"No tasks found or error extracting (check logs) for {filename}.")
            continue
            
        print(f"Extracted {len(tasks)} tasks.")
        
        # 4. Save to Sheets
        try:
            append_to_sheet(sheets_service, SPREADSHEET_ID, tasks)
            print("Successfully saved to Google Sheets.")
            
            # Move processed file
            os.makedirs(PROCESSED_DIR, exist_ok=True)
            os.rename(file_path, os.path.join(PROCESSED_DIR, filename))
            print(f"Moved {filename} to processed folder.")
            
        except Exception as e:
            print(f"Error saving to Sheets: {e}")

if __name__ == "__main__":
    main()
