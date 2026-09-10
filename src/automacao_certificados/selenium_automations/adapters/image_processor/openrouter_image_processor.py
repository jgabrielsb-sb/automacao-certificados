from automacao_certificados.selenium_automations.core.interfaces import *
from automacao_certificados.selenium_automations.core.exceptions import *
from automacao_certificados.selenium_automations.core.models import *

from openai import OpenAI, AuthenticationError, NotFoundError
import re

SERVICE_NAME = "OpenRouter"

class OpenRouterImageProcessor(ImageProcessorPort):
    def __init__(
        self,
        client: OpenAI,
        model: str = "inclusionai/ling-3.0-flash-vl:free",
    ):
        """
        The OpenRouter image processor is an implementation of the image processor port
        that uses the OpenRouter api (OpenAI-compatible) to get the text from the image.
        """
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
        """
        Gets the text from the image using the OpenRouter api.

        :param input: The input of the image processor.
        :type input: ImageProcessorInput
        :return: The output of the image processor.
        :rtype: ImageProcessorOutput
        :raises AuthenticationException: If the API key is invalid.
        :raises NotFoundError: If the model is not found.
        :raises UnexpectedImageProcessingException: If an unexpected error occurs.
        """

        try:
            base64_img = input.base64_img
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
                model=self.model,
            )
            text = chat.choices[0].message.content
            text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
            return ImageProcessorOutput(text=text)
        except AuthenticationError as e: # API KEY is invalid
            raise AuthenticationException(
                service_name=SERVICE_NAME,
                original_exception=e,
            )
        except NotFoundError as e: # Not FOUND ERROR
            import json

            error_code = json.loads(e.response.text)["error"]["code"]
            if error_code == "model_not_found": # Model is invalid
                raise InvalidParametersException(
                    service_name=SERVICE_NAME,
                    parameter_name="model",
                    parameter_value=self.model,
                    original_exception=e,
                )
            else: # Another unexpected error caused by No Found
                raise UnexpectedImageProcessingException(
                    service_name=SERVICE_NAME,
                    original_exception=e,
                )
