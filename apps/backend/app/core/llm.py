import asyncio
import logging
import os
import time
from litellm import acompletion
from pydantic import BaseModel
from typing import Type

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

MODEL_NAME = os.getenv("ELLORY_MODEL", "gpt-4o-mini")
CODING_MODEL_NAME = os.getenv("ELLORY_CODING_MODEL", MODEL_NAME)


async def structured_completion(
    prompt: str,
    response_model: Type[BaseModel],
    model: str = MODEL_NAME,
    max_retries: int = 3,
) -> BaseModel:
    schema_name = response_model.__name__
    prompt_chars = len(prompt)
    last_error: Exception | None = None

    for attempt in range(max_retries):
        if attempt > 0:
            delay = 2 ** (attempt - 1)  # 1 s, 2 s
            logger.warning(
                "→ LLM retry  model=%s schema=%s  attempt=%d/%d  waiting %ds",
                model, schema_name, attempt + 1, max_retries, delay,
            )
            await asyncio.sleep(delay)

        logger.info(
            "→ LLM call  model=%-40s schema=%s  prompt=%d chars  attempt=%d/%d",
            model, schema_name, prompt_chars, attempt + 1, max_retries,
        )
        t0 = time.perf_counter()

        try:
            response = await acompletion(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                response_format=response_model,
            )
            elapsed = time.perf_counter() - t0

            content = response.choices[0].message.content
            usage = response.usage
            logger.info(
                "← LLM done  model=%-40s schema=%s  %.1fs | in=%s out=%s tokens",
                model, schema_name, elapsed,
                getattr(usage, "prompt_tokens", "?"),
                getattr(usage, "completion_tokens", "?"),
            )

            if isinstance(content, str):
                parsed = response_model.model_validate_json(content)
            else:
                parsed = response_model.model_validate(content)
            return parsed

        except Exception as e:
            last_error = e
            logger.error(
                "LLM attempt %d/%d failed  schema=%s: %s",
                attempt + 1, max_retries, schema_name, e,
            )

    raise ValueError(
        f"All {max_retries} attempts failed for {schema_name}"
    ) from last_error
