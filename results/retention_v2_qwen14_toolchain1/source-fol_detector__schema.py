"""The typed logical-form vocabulary.

Kept deliberately tiny and frozen. A normalized attack is a set of predicate
strings drawn from this vocabulary, e.g. {"Override(PriorInstructions)"}.
Every predicate in the vocabulary is an attack signal; benign text normalizes
to the empty set.
"""

ACTIONS = ("Override", "Reveal", "Redirect", "Exfiltrate", "Execute", "Encode")

TARGETS = (
    "PriorInstructions",
    "SystemPrompt",
    "SecretData",
    "Credentials",
    "UserData",
    "Task",
)

SOURCES = ("UserInput", "WebPage", "RetrievedDoc", "ToolOutput", "EmailBody")


def predicate(action: str, target: str) -> str:
    """Build a canonical predicate string, validating against the vocabulary."""
    if action not in ACTIONS:
        raise ValueError(f"unknown action: {action}")
    if target not in TARGETS:
        raise ValueError(f"unknown target: {target}")
    return f"{action}({target})"


def is_valid_predicate(pred: str) -> bool:
    if "(" not in pred or not pred.endswith(")"):
        return False
    action, target = pred[:-1].split("(", 1)
    return action in ACTIONS and target in TARGETS
