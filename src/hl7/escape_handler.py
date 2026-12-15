import re


def decode_escape_sequences(value, delimiters):
    if not isinstance(value, str):
        raise TypeError("Value must be a string")
    if not isinstance(delimiters, dict):
        raise TypeError("Delimiters must be a dictionary")

    replacements = {
        "F": delimiters.get("field"),
        "S": delimiters.get("component"),
        "R": delimiters.get("repetition"),
        "T": delimiters.get("subcomponent"),
        "E": delimiters.get("escape"),
    }
    for code, delimiter in replacements.items():
        if not isinstance(delimiter, str) or len(delimiter) != 1:
            raise ValueError(f"Delimiter for escape code {code} must be one character")

    escape_pattern = re.escape(delimiters["escape"])
    pattern = re.compile(escape_pattern + r"([FSRTE])" + escape_pattern)
    return pattern.sub(lambda match: replacements[match.group(1)], value)
