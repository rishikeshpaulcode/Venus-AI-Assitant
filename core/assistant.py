
from mode_router import ModeRouter
from modes.memory import MemoryMode
from modes.explain import ExplainMode
from modes.think import ThinkMode
from modes.generate import GenerateMode


class VenusAssistant:

    def __init__(self):

        self.router = ModeRouter()

        self.handlers = {
            "memory": MemoryMode(),
            "explain": ExplainMode(),
            "think": ThinkMode(),
            "generate": GenerateMode()
        }

    def ask(self, prompt):

        # Identify the requested mode and extract the query.
        request = self.router.parse(prompt)

        mode = request["mode"]
        query = request["query"]

        # Check whether the selected mode is implemented.
        if mode not in self.handlers:
            return (
                f"The /{mode} mode has not been implemented yet."
            )

        # Dispatch the request to the appropriate handler.
        handler = self.handlers[mode]

        return handler.ask(query)


if __name__ == "__main__":

    assistant = VenusAssistant()

    print("Venus Assistant")
    print("----------------")
    print("Default mode: /explain")

    while True:

        prompt = input("\nYou: ").strip()

        if prompt.lower() in ("exit", "quit"):
            break

        if not prompt:
            continue

        try:
            answer = assistant.ask(prompt)
            print(f"\nVenus: {answer}")

        except Exception as error:
            print(f"\nError: {error}")
