# Prompt Engineering Case Study

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/badge/uv-package%20manager-DE5FE9?logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-API-6467F2)](https://openrouter.ai/)
[![Gemini](https://img.shields.io/badge/Gemini-3.5%20Flash%20Lite-8E75B2?logo=googlegemini&logoColor=white)](https://openrouter.ai/google)
[![Rich](https://img.shields.io/badge/Rich-terminal%20UI-FAE24C)](https://github.com/Textualize/rich)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-charts-11557C)](https://matplotlib.org/)
[![Case study](https://img.shields.io/badge/Read-the%20case%20study-0070f3)](https://saadh393.github.io/projects/prompt-technique-cost)

I wanted to know how often Zero-shot, Few-shot and Chain-of-Thought prompts get the answer right, and what each right answer costs. This is the code I used to find out. It runs the same test set through all three styles on one cheap model and records accuracy, tokens, latency and dollars for every call.

The write-up, with the results and what they mean for a business, lives here:
**[Paid 6x more for worse answers](https://saadh393.github.io/projects/prompt-technique-cost)**

## Charts from my run

These come straight out of `charts.py`. Each run draws five, and here are two from each job.

**Support ticket routing**

<table>
  <tr>
    <td><img src="assets/routing-accuracy.png" alt="Accuracy by prompt technique for support ticket routing"></td>
    <td><img src="assets/routing-cost-vs-accuracy.png" alt="Cost per 1,000 requests against accuracy for support ticket routing"></td>
  </tr>
</table>

**Product catalog tagging**

<table>
  <tr>
    <td><img src="assets/catalog-accuracy.png" alt="Accuracy by prompt technique for product catalog tagging"></td>
    <td><img src="assets/catalog-cost-vs-accuracy.png" alt="Cost per 1,000 requests against accuracy for product catalog tagging"></td>
  </tr>
</table>

## What's in the test

There are two jobs, 40 labeled items each, split into easy, medium and hard.

`routing` sends support tickets to Billing, Technical, Refund, Account or Urgent. The hard tickets try to push the model around with fake instructions, guilt trips, made-up emergencies and bad math.

`catalog` tags seller listings as Electronics, Accessories, Home, Media or Outdoor. The store has its own conventions that only show up in labeled examples, plus a set of listings that try bribes and threats to get a better category.

Both run on Gemini 3.5 Flash Lite through OpenRouter, with the model's own reasoning turned down to minimal so any extra thinking has to come from the prompt.

## Running it

You'll need [uv](https://docs.astral.sh/uv/) and an [OpenRouter](https://openrouter.ai/) key.

```bash
cp .env.example .env
```

Put your key in `.env` as `OPEN_ROUTER_KEY`, then:

```bash
uv sync
uv run main.py --case routing
uv run main.py --case catalog
```

Each run makes 120 calls and costs about two cents. Results go to `results/<case>/results.json`, and five charts land in `results/<case>/charts/`.

To redraw the tables and charts from a saved run without calling the API:

```bash
uv run main.py --case catalog --charts-only
```

## How it's laid out

| File | What it does |
| --- | --- |
| `data/routing.json`, `data/catalog.json` | The labeled test items |
| `cases.py` | Task text, labels, few-shot examples and reasoning steps for each job |
| `prompts.py` | Builds the three prompt styles |
| `models.py` | Model id and price per million tokens |
| `llm.py` | OpenRouter calls with retries |
| `evaluation.py` | Parses answers and works out accuracy and cost |
| `report.py` | Terminal tables |
| `charts.py` | The PNG charts |
| `main.py` | Runs everything |

## A few things to know

Cost is input tokens times the input price, plus output and thinking tokens times the output price. Prices are in `models.py`, so update them if OpenRouter changes them.

A failed API call is left out of accuracy instead of counted as wrong, so a bad network day doesn't look like a bad prompt. An answer the parser can't read does count as wrong.

The few-shot examples aren't taken from the test set. I wrote the test items and labels myself, so treat the numbers as one experiment on my own data. Swapping in your own data is the most useful thing you can do with this repo.
