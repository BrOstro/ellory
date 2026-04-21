import logging
import os
from litellm import completion
from pydantic import BaseModel
from typing import Type

from dotenv import load_dotenv

load_dotenv()  # Make sure this runs early

logger = logging.getLogger(__name__)

MODEL_NAME = os.getenv("ELLORY_MODEL", "gpt-4o-mini")


async def structured_completion(prompt: str, response_model: Type[BaseModel]):
    schema_name = response_model.__name__
    logger.debug("LLM call: model=%s schema=%s prompt_chars=%d", MODEL_NAME, schema_name, len(prompt))

    response = completion(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        response_format=response_model,
    )

    content = response.choices[0].message.content

    try:
        if isinstance(content, str):
            parsed = response_model.model_validate_json(content)
        else:
            parsed = response_model.model_validate(content)
        return parsed
    except Exception as e:
        try:
            return response_model.model_validate(content)
        except Exception:
            logger.error("Failed to parse %s response: %s", schema_name, e)
            raise ValueError(f"Failed to parse structured output: {e}\nContent: {content}") from e