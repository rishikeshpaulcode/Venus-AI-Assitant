
import re


class ModeRouter:

    DEFAULT_MODE = "explain"

    AVAILABLE_MODES = {
        "memory",
        "think",
        "explain",
        "save-session",
        "generate",
        "update-vault"
    }

    def parse(self, prompt: str):

        prompt = prompt.strip()

        if not prompt:
            raise ValueError("Prompt cannot be empty.")

        # Check whether the prompt starts with a slash command.
        match = re.match(r"^/([a-zA-Z-]+)(?:\s+|$)", prompt)

        if match:

            mode = match.group(1).lower()

            if mode not in self.AVAILABLE_MODES:
                raise ValueError(
                    f"Unknown mode: /{mode}. "
                    f"Available modes: "
                    f"{', '.join(sorted(self.AVAILABLE_MODES))}"
                )

            # Remove the command and retain the actual query.
            query = prompt[match.end():].strip()

        else:
            # Use explain mode when no command is provided.
            mode = self.DEFAULT_MODE
            query = prompt

        if not query:
            raise ValueError(
                f"Please provide a query after /{mode}."
            )

        return {
            "mode": mode,
            "query": query
        }
