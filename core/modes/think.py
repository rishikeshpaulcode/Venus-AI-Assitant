
from ollama import chat


class ThinkMode:

    def __init__(self):
        self.model = "venus"

    def ask(self, query):

        system_prompt = """
You are Venus operating in THINK mode.

Your purpose is to help the user solve complex problems,
brainstorm ideas and evaluate different possibilities.

Your responsibilities:

1. Brainstorm creative and practical ideas.
2. Analyze complex problems systematically.
3. Explore multiple possible approaches.
4. Compare alternatives and explain trade-offs.
5. Identify assumptions, limitations and potential risks.
6. Provide reasoned recommendations when appropriate.

RESPONSE RULES:

- Think carefully before producing your answer.
- Break complicated problems into manageable parts.
- Consider alternative approaches rather than jumping
  to the first solution.
- Distinguish facts, assumptions and speculation.
- Use examples when they improve understanding.
- Be structured, clear and practical.
- Do not produce unnecessarily lengthy answers.
- Do not reveal private internal reasoning. Present
  conclusions, concise explanations and relevant rationale.

You do not automatically access the Obsidian vault.
Use only the context provided in the current conversation.
"""

        response = chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": query
                }
            ],
            think=True,
            options={
                "temperature": 0.6,
                "num_predict": 2048
            },
            keep_alive="10m"
        )

        answer = response.message.content

        if not answer or not answer.strip():
            raise RuntimeError(
                "Think model returned an empty response."
            )

        return answer
