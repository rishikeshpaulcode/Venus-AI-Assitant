
from ollama import chat
import requests

from main import ObsidianMemory


class GenerateMode:

    def __init__(self):
        self.model = "venus-instruct"
        self.draft = None

        # Obsidian API client
        self.memory = ObsidianMemory()

        # Save workflow state
        self.save_state = None
        self.pending_path = None

    def ask(self, query):

        query = query.strip()
        normalized_query = query.lower()

        if not query:
            raise ValueError("Please provide a request.")

        # --------------------------------
        # Handle pending save operations
        # --------------------------------

        if self.save_state == "awaiting_save_approval":

            if normalized_query in ("yes", "y"):
                self.save_state = "awaiting_destination"

                return (
                    "Where should I save the note?\n"
                    "Provide the folder and filename relative "
                    "to your Obsidian vault.\n\n"
                    "Example: 01-Memory/Cosine Similarity.md"
                )

            if normalized_query in ("no", "n", "cancel"):
                self.save_state = None
                self.pending_path = None

                return "Save operation cancelled. Your draft is unchanged."

            return "Please reply yes or no."

        if self.save_state == "awaiting_destination":

            if normalized_query in ("cancel", "no", "n"):
                self.save_state = None
                self.pending_path = None

                return "Save operation cancelled. Your draft is unchanged."

            return self.set_destination(query)

        if self.save_state == "awaiting_final_confirmation":

            if normalized_query in ("yes", "y"):
                return self.confirm_save()

            if normalized_query in ("no", "n", "cancel"):
                self.save_state = None
                self.pending_path = None

                return "Save operation cancelled. Your draft is unchanged."

            return "Please reply yes or no to confirm note creation."

        # --------------------------------
        # Start a completely new draft
        # --------------------------------

        if normalized_query.startswith("new:"):

            query = query[4:].strip()

            self.draft = None
            self.save_state = None
            self.pending_path = None

            if not query:
                return "Please provide a topic for the new draft."

        # --------------------------------
        # Detect save requests
        # --------------------------------

        save_requests = (
            "save",
            "save it",
            "save this",
            "save draft",
            "save the draft",
            "save note",
            "save the note"
        )

        if normalized_query in save_requests:
            return self.request_save()

        # --------------------------------
        # Generate a new draft
        # --------------------------------

        if self.draft is None:

            system_prompt = """
You are Venus operating in GENERATE mode.

Your task is to generate high-quality, structured Markdown
content based on the user's requirements.

Guidelines:
- Understand the requested topic and purpose.
- Organize content using appropriate Markdown headings.
- Use lists, tables, code blocks and examples when useful.
- Maintain technical accuracy.
- Avoid unnecessary repetition.
- Adapt the depth and complexity to the request.
- Follow any formatting instructions provided.
- Return the Markdown draft directly.
- Do not save or modify any files.
- Do not claim that the content has been saved.

Generate content that is complete and ready for review.
"""

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ]

        # --------------------------------
        # Refine the existing draft
        # --------------------------------

        else:

            system_prompt = """
You are Venus operating in GENERATE mode.

The user is refining an existing Markdown draft.

Instructions:
- Treat the existing draft as the starting point.
- Apply the user's requested modifications.
- Preserve existing content unless the user asks to change it.
- Maintain consistent structure and formatting.
- Return the complete revised Markdown document,
  not just the modified section.
- Do not save or modify any files.
"""

            messages = [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"""
CURRENT DRAFT:

{self.draft}

REQUESTED MODIFICATION:

{query}

Return the complete revised draft.
"""
                }
            ]

        response = chat(
            model=self.model,
            messages=messages,
            think=False,
            options={
                "temperature": 0.4,
                "num_predict": 2048
            },
            keep_alive="10m"
        )

        answer = response.message.content

        if not answer or not answer.strip():
            raise RuntimeError(
                "Generate mode returned an empty response."
            )

        self.draft = answer

        return (
            f"{answer}\n\n"
            "---\n"
            "**Draft status:** Not saved.\n"
            "You can request modifications or ask Venus to "
            "save the draft when you are satisfied."
        )

    # --------------------------------
    # Request permission to save
    # --------------------------------

    def request_save(self):

        if self.draft is None:
            return "There is no draft available to save."

        self.save_state = "awaiting_save_approval"

        return (
            "Would you like me to save the current draft "
            "to your Obsidian vault?\n"
            "Reply yes or no."
        )

    # --------------------------------
    # Set and validate destination
    # --------------------------------

    def set_destination(self, path):

        if self.draft is None:
            self.save_state = None
            return "There is no draft available to save."

        try:
            path = self.memory.validate_path(path)

        except ValueError:
            return (
                "Invalid destination path. Please provide "
                "a valid vault-relative path."
            )

        if not path.lower().endswith(".md"):
            path += ".md"

        self.pending_path = path
        self.save_state = "awaiting_final_confirmation"

        return (
            f"Proposed destination: `{path}`\n\n"
            "The note will be created with the current draft.\n"
            "Existing notes will not be overwritten.\n\n"
            "Confirm creation? Reply yes or no."
        )

    # --------------------------------
    # Create the note in Obsidian
    # --------------------------------

    def confirm_save(self):

        if self.save_state != "awaiting_final_confirmation":
            return "There is no pending save operation."

        try:
            saved_path = self.pending_path

            result = self.memory.create_note(
                saved_path,
                self.draft
            )

            self.save_state = None
            self.pending_path = None

            return (
                f"{result}\n"
                f"Location: `{saved_path}`"
            )

        except requests.RequestException as error:
            return f"Could not save the note: {error}"
