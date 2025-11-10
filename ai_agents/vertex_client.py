from google import genai
from google.generativeai import types

class VertexClient:
    def __init__(self, project, location):
        self.client = genai.Client(
            vertexai=True, project=project, location=location
        )
        self.model = "gemini-2.5-flash-lite-preview-06-17"

    def generate_text(self, prompt):
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=[prompt],
            )
            return response.text
        except Exception as e:
            print(f"Error generating text with Vertex AI: {e}")
            return "Error: Could not get a response from the AI."
