from src.hl7.escape_handler import decode_escape_sequences
from src.hl7.parser import get_delimiters


def test_decode_escape_sequences_replaces_all_standard_codes():
    delimiters = get_delimiters("MSH*%$!&*")
    value = "!F! !S! !R! !T! !E!"

    assert decode_escape_sequences(value, delimiters) == "* % $ & !"


def test_decode_escape_sequences_leaves_plain_and_unknown_text_unchanged():
    delimiters = get_delimiters("MSH|^~\\&|")
    value = r"Plain text, \X\, and an incomplete \F"

    assert decode_escape_sequences(value, delimiters) == value


def test_decode_escape_sequences_handles_multiple_sequences_in_one_string():
    delimiters = get_delimiters("MSH|^~\\&|")
    value = r"start\F\middle\S\end\R\\T\last"

    assert decode_escape_sequences(value, delimiters) == "start|middle^end~&last"
