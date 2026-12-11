from prompt_toolkit.completion import Completer, Completion
class ResourceCompleter(Completer):
    def __init__(self, resources):
        self.resources = resources
    def get_completions(self, document, complete_event):
        text = document.text_before_cursor
        at_index = text.rfind("@")
        if at_index == -1:
            return
        query = text[at_index + 1:]
        if " " in query:
            return
        for resource_name in self.resources:
            if resource_name.lower().startswith(query.lower()):
                yield Completion(
                    resource_name,
                    start_position=-len(query),
                    display=resource_name
                )
