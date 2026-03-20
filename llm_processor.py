import json
import os
from google import genai
from google.genai import types
import logging
import time

class LLMVideoAssistant:
    def __init__(self, api_key=None):
        self.logger = logging.getLogger(__name__)
        # Using Gemini API Key
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            self.logger.warning("No Gemini API key provided!")
        self.client = genai.Client(api_key=self.api_key)
        
        logging.basicConfig(level=logging.INFO)
        
        self.error_patterns = [
            "An unexpected error occurred",
            "Please try again later",
        ]
    
    def _generate_content_with_retry(self, prompt, system_instruction=None, model='gemini-1.5-flash', temperature=0.7, max_retries=3):
        """Generic generation handler with retries and error logging."""
        for attempt in range(max_retries):
            try:
                config = types.GenerateContentConfig(temperature=temperature)
                if system_instruction:
                    config.system_instruction = system_instruction

                response = self.client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=config
                )
                
                content = response.text.strip()
                
                # Check for error patterns
                if any(error in content for error in self.error_patterns):
                    self.logger.error("Error pattern detected in LLM response")
                    return None
                
                return content
            except Exception as e:
                self.logger.error(f"LLM request error: {e}")
            
            # Exponential backoff before next retry
            if attempt < max_retries - 1:
                time.sleep(5 ** attempt)
        
        return None

    def generate_keywords(self, caption, max_keywords=5):
        """
        Generate relevant keywords based on the caption.
        Returns a list of clean keywords.
        """
        if not caption:
            self.logger.error("No caption provided for keyword generation")
            return []

        system_prompt = (
            "Extract exactly 5 specific, visual-friendly keywords from the text. "
            "Return ONLY a comma-separated list of single words or short phrases. "
            "Example: technology, innovation, computer screen, typing, office"
        )

        content = self._generate_content_with_retry(
            prompt=caption,
            system_instruction=system_prompt,
            temperature=0.2
        )
        
        self.logger.info(f"LLM response: {content}")
        print(content)

        if content:
            # Clean and format keywords
            keywords = [
                keyword.strip().strip("'[]\"")  # Remove quotes, brackets, and whitespace
                for keyword in content.split(',')
                if keyword.strip()
            ]
            self.logger.info(f"Generated keywords: {keywords}")
            return keywords
        return []

    def validate_media(self, caption, video_candidates):
        """
        Validate that the chosen videos align with the post content.
        Uses the vision model to reason about image/video content.
        """
        if not caption or not video_candidates:
            self.logger.error("Missing caption or video candidates for validation")
            return None

        video_descriptions = []
        for v in video_candidates:
            desc = (
                f"Video ID: {v.get('id')}\n"
                f"URL: {v.get('url')}\n"
                f"Duration: {v.get('duration', 'N/A')}s\n"
                f"User: {v.get('user', {}).get('name', 'Unknown')}\n"
                f"Possible Tags: {', '.join(v.get('tags', [])) if v.get('tags') else 'No tags'}\n"
            )
            video_descriptions.append(desc)

        combined_description = "\n\n".join(video_descriptions)

        system_prompt = (
            "You are a vision-aware assistant that matches textual descriptions of videos to a given caption. "
            "Given the Instagram caption and several candidate videos with metadata, identify which videos "
            "are thematically best aligned with the caption. Only return the IDs of the most relevant videos.\n\n"
            "Instructions:\n"
            "1- Analyze the caption and the provided video metadata.\n"
            "2- Choose only the videos that best match the themes/keywords of the caption.\n"
            "3- Return their IDs in a comma-separated list, with no extra explanation."
        )

        prompt = f"Caption:\n{caption}\n\nVideos:\n{combined_description}"

        content = self._generate_content_with_retry(
            prompt=prompt,
            system_instruction=system_prompt,
            model='gemini-1.5-flash', # Or gemini-1.5-pro for more complex reasoning
            temperature=0.1
        )

        if content:
            # Expecting a comma-separated list of IDs
            chosen_ids = [c.strip() for c in content.split(',') if c.strip().isdigit()]
            # Filter original candidates by chosen IDs
            filtered = [v for v in video_candidates if str(v.get('id')) in chosen_ids]
            return filtered if filtered else []
        return []

    def finalize_caption(self, caption, chosen_videos, keywords):
        """
        Given the chosen videos and keywords, refine the caption to incorporate the keywords naturally 
        and ensure it aligns well with the visuals.
        """
        if not caption:
            self.logger.error("No initial caption provided for finalization")
            return None

        # Describe chosen videos briefly for context
        video_list_str = ""
        for v in chosen_videos:
            video_list_str += f"Video ID: {v.get('id')}, User: {v.get('user', {}).get('name', 'Unknown')}, Duration: {v.get('duration', 'N/A')}s\n"

        keyword_str = ", ".join(keywords) if keywords else "No specific keywords"

        system_prompt = (
            "You are a creative content editor. You have a draft Instagram caption and some keywords, along "
            "with a selection of videos chosen for their thematic relevance.\n"
            "Your task:\n"
            "1- Integrate the keywords naturally into the caption without breaking coherence.\n"
            "2- Ensure the caption reflects the theme of the chosen videos.\n"
            "3- Maintain language quality and formatting.\n"
            "4- Return only the refined caption."
        )

        prompt = (
            f"Original Caption:\n{caption}\n\n"
            f"Keywords: {keyword_str}\n\n"
            f"Chosen Videos:\n{video_list_str}"
        )

        new_caption = self._generate_content_with_retry(
            prompt=prompt,
            system_instruction=system_prompt,
            temperature=0.3
        )
        return new_caption

    def generate_video_script(self, instagram_caption: str) -> str:
        """Convert Instagram caption into an engaging 30-second video script"""
        self.logger.info("Generating video script using Gemini")

        try:
            system_prompt = (
                "Convert the given Instagram tech news caption into a 30-second video script. "
                "The script should be:\n"
                "1. Engaging and conversational\n"
                "2. Around 75-85 words (ideal for 30-second narration)\n"
                "3. Start with a hook\n"
                "4. Include key points from the original content\n"
                "5. End with a clear conclusion\n"
                "Return ONLY the script text, no additional formatting."
            )

            content = self._generate_content_with_retry(
                prompt=instagram_caption,
                system_instruction=system_prompt,
                temperature=0.7
            )

            if not content:
                self.logger.error("Failed to generate video script")
                return None

            return content.strip()

        except Exception as e:
            self.logger.error(f"Error generating video script: {e}")
            return None
