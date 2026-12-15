_START_BLOCK = b"\x0b"
_END_BLOCK = b"\x1c"
_CARRIAGE_RETURN = b"\x0d"


def encode_mllp(message):
    if not isinstance(message, bytes):
        raise TypeError("HL7 message must be bytes")
    if not message:
        raise ValueError("HL7 message must not be empty")
    if _START_BLOCK in message or _END_BLOCK in message:
        raise ValueError("HL7 message must not contain MLLP framing bytes")

    return _START_BLOCK + message + _END_BLOCK + _CARRIAGE_RETURN


def decode_mllp(data):
    if not isinstance(data, bytes):
        raise TypeError("MLLP data must be bytes")
    if not data.startswith(_START_BLOCK):
        raise ValueError("MLLP frame is missing the start block")
    if not data.endswith(_END_BLOCK + _CARRIAGE_RETURN):
        raise ValueError("MLLP frame must end with end block and carriage return")

    message = data[len(_START_BLOCK):-len(_END_BLOCK + _CARRIAGE_RETURN)]
    if not message:
        raise ValueError("MLLP frame must contain a message")
    if _START_BLOCK in message or _END_BLOCK in message:
        raise ValueError("MLLP message contains unexpected framing bytes")

    return message
