import os
from google import genai
from google.genai import types
import logging
import time

class GroqTranslator:
    def __init__(self, api_key=None):
        self.logger = logging.getLogger(__name__)
        # Using Gemini API Key
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            self.logger.warning("No Gemini API key provided!")
        self.client = genai.Client(api_key=self.api_key)
        
        # Configure logging
        logging.basicConfig(level=logging.INFO)
        
        # Error message patterns to check
        self.error_patterns = [
            "An unexpected error occurred",
            "Please try again later",
        ]

    def _validate_translation(self, text):
        """Validate the output doesn't contain error messages."""
        if not text:
            return False
            
        for pattern in self.error_patterns:
            if pattern in text:
                self.logger.error(f"Error pattern found in output: {pattern}")
                return False
        return True

    def translate_to_persian(self, content, max_retries=3):
        """
        Previously translated to Persian; now returns English content directly.
        The function name is kept for backward compatibility.
        """
        self.logger.info("Using content in English (no translation needed)")

        if not content:
            self.logger.error("Empty content provided")
            return None

        # Content is already in English — return as-is
        return content.strip() if content else None

    def extract_proper_nouns(self, content):
        if not content:
            self.logger.error("Empty content provided")
            return None

        system_prompt = (
            "You are a professional text editor.\n"
            "1- Identify all proper nouns such as company names, person names, and specific named entities.\n"
            "2- Ensure all proper nouns are correctly capitalized.\n"
            "3- Preserve the context and ensure emojis remain intact.\n"
            "4- Provide a final formatted response that maintains the text's original meaning and tone.\n"
            "5- Do not add explanations, only return the processed text."
        )

        try:
            response = self.client.models.generate_content(
                model='gemini-1.5-flash',
                contents=content,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.1,
                )
            )

            processed_text = response.text.strip()

            # Check for error messages before returning
            if any(error in processed_text for error in self.error_patterns):
                self.logger.error("Error message detected in processing")
                return None

            return processed_text

        except Exception as e:
            self.logger.error(f"Proper noun extraction error: {e}")
            return None

    def summarize_for_instagram(self, content, max_chars):
        """Summarize content to fit platform character limits using Gemini."""
        if not content or len(content) <= max_chars:
            return content

        system_prompt = (
            "You are a content summarizer specialized in maintaining key information while reducing text length.\n"
            f"Summarize the following text to be under {max_chars} characters while:\n"
            "1- Maintaining key information and proper nouns\n"
            "2- Keeping the text in English\n"
            "3- Keeping essential emojis\n"
            "4- Ensuring the summary is coherent and engaging\n"
            "5- Provide only the final summarized text, no explanations."
        )

        try:
            response = self.client.models.generate_content(
                model='gemini-1.5-flash',
                contents=content,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.3,
                )
            )
            
            summarized_text = response.text.strip()
            
            if len(summarized_text) > max_chars:
                summarized_text = summarized_text[:max_chars-3] + "..."
                
            return summarized_text
            
        except Exception as e:
            self.logger.error(f"Summarization error: {e}")
            return content[:max_chars-3] + "..." if len(content) > max_chars else content
