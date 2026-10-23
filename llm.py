import os
import time

from dotenv import load_dotenv
from openrouter import OpenRouter, errors
from openrouter.utils import BackoffStrategy, RetryConfig

load_dotenv()

client = OpenRouter(
    api_key=os.getenv("OPEN_ROUTER_KEY"),
    retry_config=RetryConfig("backoff", BackoffStrategy(2000, 60000, 2, 300000), True, ["429", "5XX"]),
)


def ask(prompt, model):
    start = time.time()
    try:
        response = client.chat.send(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            reasoning={"effort": "minimal"},
        )
    except errors.OpenRouterError as e:
        if e.status_code in (400, 401, 402, 403, 404):
            raise
        return {"error": str(e)}

    usage = response.usage
    details = usage.completion_tokens_details
    thinking = (details.reasoning_tokens if details else 0) or 0
    return {
        "text": (response.choices[0].message.content or "").strip(),
        "input_tokens": usage.prompt_tokens,
        "output_tokens": usage.completion_tokens - thinking,
        "thinking_tokens": thinking,
        "ms": round((time.time() - start) * 1000),
    }
