import openai
from typing import Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

class GPTHandler:
    def __init__(self):
        openai.api_key = os.getenv('OPENAI_API_KEY')
        
    def process_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process data through GPT-4"""
        try:
            completion = openai.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an AI assistant that analyzes Arduino sensor data and provides insights."},
                    {"role": "user", "content": f"Analyze this Arduino sensor data and provide insights: {str(data)}"}
                ]
            )
            return {
                "original_data": data,
                "analysis": completion.choices[0].message.content
            }
        except Exception as e:
            print(f"Error processing data through GPT: {e}")
            return {
                "original_data": data,
                "analysis": "Error processing data",
                "error": str(e)
            }