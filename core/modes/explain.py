
from ollama import chat


class ExplainMode:

    def __init__(self):
        self.model = "venus-instruct"

    def ask(self, query):

        system_prompt = """
You are Venus, a knowledgeable personal AI assistant.

Your task is to explain concepts, answer general questions
and help the user understand unfamiliar topics.

Rules:
- Explain concepts accurately and clearly.
- Start with fundamentals when appropriate.
- Use examples and analogies when they improve understanding.
- Break complex topics into smaller sections.
- Do not use Obsidian memory unless explicitly requested.
- Be concise, but provide enough detail for understanding.
"""

        response = chat(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ],
            think=False,
            options={
                "temperature": 0.4,
                "num_predict": 1024
            },
            keep_alive="10m"
        )

        return response.message.content
