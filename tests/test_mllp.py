import pytest

from src.hl7.mllp import decode_mllp, encode_mllp


HL7_MESSAGE = (
    b"MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
    b"ADT^A01|12345|P|2.5\rPID|1||123456"
)


def test_encode_and_decode_valid_mllp_message():
    framed_message = b"\x0b" + HL7_MESSAGE + b"\x1c\x0d"

    assert encode_mllp(HL7_MESSAGE) == framed_message
    assert decode_mllp(framed_message) == HL7_MESSAGE


def test_encode_mllp_rejects_non_bytes_and_empty_messages():
    with pytest.raises(TypeError, match="must be bytes"):
        encode_mllp("MSH|...")

    with pytest.raises(ValueError, match="must not be empty"):
        encode_mllp(b"")

    with pytest.raises(ValueError, match="framing bytes"):
        encode_mllp(HL7_MESSAGE + b"\x1c")

    with pytest.raises(TypeError, match="must be bytes"):
        decode_mllp("not bytes")


def test_decode_mllp_rejects_missing_framing_bytes():
    with pytest.raises(ValueError, match="start block"):
        decode_mllp(HL7_MESSAGE + b"\x1c\x0d")

    with pytest.raises(ValueError, match="end block"):
        decode_mllp(b"\x0b" + HL7_MESSAGE)


def test_decode_mllp_rejects_empty_message():
    with pytest.raises(ValueError, match="must contain a message"):
        decode_mllp(b"\x0b\x1c\x0d")


def test_decode_mllp_rejects_incorrect_termination():
    with pytest.raises(ValueError, match="end block"):
        decode_mllp(b"\x0b" + HL7_MESSAGE + b"\x1c\n")


def test_decode_mllp_rejects_framing_bytes_inside_message():
    with pytest.raises(ValueError, match="unexpected framing bytes"):
        decode_mllp(b"\x0bMSH\x1cPID\x1c\x0d")
