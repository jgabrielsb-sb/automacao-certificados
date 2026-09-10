from automacao_certificados.selenium_automations.core.interfaces import *
from automacao_certificados.selenium_automations.core.exceptions import *
from automacao_certificados.selenium_automations.core.models import *
from openai import OpenAI, AuthenticationError, NotFoundError
import re

SERVICE_NAME = "OpenRouter"

class OpenRouterSingleLetterImageProcessor(ImageProcessorPort):
    def __init__(
        self,
        client: OpenAI,
        model: str = "inclusionai/ling-3.0-flash-vl:free",
    ):
        if not isinstance(model, str):
            raise ValueError("model must be a string")

        if not isinstance(client, OpenAI):
            raise ValueError("client must be an OpenAI client")

        super().__init__()

        self.client = client
        self.model = model

    def get_text(
        self,
        input: ImageProcessorInput
    ) -> ImageProcessorOutput:
        try:
            base64_img = input.base64_img
            chat = self.client.chat.completions.create(
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text",
                         "text": (
                            "This is a captcha image containing exactly ONE alphanumeric character — "
                            "either a single letter (A-Z) or a single digit (0-9). "
                            "Your response must be that single character and nothing else. "
                            "If the character is a letter, always return it in UPPERCASE. "
                            "Do NOT output punctuation, symbols, spaces, or any explanation. "
                            "Valid responses are only: an uppercase letter (A-Z) or a digit (0-9). "
                            "Characters like '.', ',', '!', '@', '#', '?', '-' are NEVER correct answers."
                         )},
                        {"type": "image_url",
                         "image_url": {"url": f"data:image/png;base64,{base64_img}"}}
                    ],
                }],
                model=self.model,
            )

            text = chat.choices[0].message.content
            text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
            text = text.upper()
            return ImageProcessorOutput(text=text)
        except AuthenticationError as e:
            raise AuthenticationException(
                service_name=SERVICE_NAME,
                original_exception=e,
            )
        except NotFoundError as e:
            import json

            error_code = json.loads(e.response.text)["error"]["code"]
            if error_code == "model_not_found":
                raise InvalidParametersException(
                    service_name=SERVICE_NAME,
                    parameter_name="model",
                    parameter_value=self.model,
                    original_exception=e,
                )
            else:
                raise UnexpectedImageProcessingException(
                    service_name=SERVICE_NAME,
                    original_exception=e,
                )
