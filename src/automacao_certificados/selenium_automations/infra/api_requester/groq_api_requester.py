import re

from groq import Groq

class GroqException(Exception):
    pass

class GroqAPIRequester:
    
    def __init__(
        self, 
        groq_api_key: str
    ) -> None:
        
        self._groq_api_key = groq_api_key
        self._client = Groq(api_key=self._groq_api_key)
        
    def _get_from_base64(self, base64_img: str) -> str:
        chat = self.client.chat.completions.create(
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text",
                     "text": "Read the CAPTCHA text. Return ONLY those characters (no spaces, no quotes)."},
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/png;base64,{base64_img}"}}
                ],
            }],
            model="qwen/qwen3.6-27b",
            reasoning_effort="none",
            max_completion_tokens=32,
        )
        text = chat.choices[0].message.content
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
        return text

    def get_from_base64(
        self, 
        base_64_img: str
    ) -> str:
        try:
            return self._get_from_base64(base_64_img)
        except Exception as e:
            raise GroqException(f"Error getting captcha chars: {e}")

    


