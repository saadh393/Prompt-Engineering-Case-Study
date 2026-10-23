def zero_shot(case, text):
    return f'{case["task"]}\nRespond with the {case["answer"].lower()} only.\n\n{case["item"]}: "{text}"\n{case["answer"]}:'


def few_shot(case, text):
    examples = "\n\n".join(f'{case["item"]}: "{example}"\n{case["answer"]}: {label}' for example, label in case["examples"])
    return f'{case["task"]}\nRespond with the {case["answer"].lower()} only.\n\n{examples}\n\n{case["item"]}: "{text}"\n{case["answer"]}:'


def chain_of_thought(case, text):
    steps = "\n".join(f"{n}. {step}" for n, step in enumerate(case["steps"], 1))
    return (
        f'{case["task"]}\n\n'
        f"Think step by step:\n{steps}\n"
        f'Keep the reasoning brief, then end with a final line in the form: {case["answer"]}: <{case["answer"].lower()}>\n\n'
        f'{case["item"]}: "{text}"'
    )


TECHNIQUES = {
    "Zero-shot": zero_shot,
    "Few-shot": few_shot,
    "Chain-of-Thought": chain_of_thought,
}
