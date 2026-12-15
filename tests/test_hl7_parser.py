from src.hl7.parser import parse_message


def test_parse_message_uses_msh_delimiters_and_preserves_msh_fields():
    message = (
        "MSH*%$!&*HOSPITAL*SYSTEM*LAB*SYSTEM*202612141200**"
        "ADT%A01*12345*P*2.5\n"
        "PID*1**123456%%%HOSPITAL&FACILITY$789012%%%SECONDARY&ALT**"
        "DOE%JOHN**19900101*M*"
    )

    parsed = parse_message(message)

    assert parsed["delimiters"] == {
        "field": "*",
        "component": "%",
        "repetition": "$",
        "escape": "!",
        "subcomponent": "&",
    }
    assert parsed["message_type"] == "ADT"
    assert parsed["trigger_event"] == "A01"
    assert parsed["message_control_id"] == "12345"
    assert parsed["processing_id"] == "P"
    assert parsed["version"] == "2.5"

    segments = parsed["segments"]
    assert [segment["segment"] for segment in segments] == ["MSH", "PID"]
    assert segments[0]["fields"][:3] == [
        [[["*"]]],
        [[["%$!&"]]],
        [[["HOSPITAL"]]],
    ]
    assert segments[1]["fields"] == [
        [[["1"]]],
        [[[""]]],
        [
            [
                ["123456"],
                [""],
                [""],
                ["HOSPITAL", "FACILITY"],
            ],
            [
                ["789012"],
                [""],
                [""],
                ["SECONDARY", "ALT"],
            ],
        ],
        [[[""]]],
        [[["DOE"], ["JOHN"]]],
        [[[""]]],
        [[["19900101"]]],
        [[["M"]]],
        [[[""]]],
    ]


def test_parse_message_decodes_escaped_characters_inside_field_values():
    message = (
        "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
        "ADT^A01|12345|P|2.5\n"
        "ZXX|ALPHA\\F\\BETA\\S\\GAMMA\\R\\DELTA\\T\\EPSILON\\E\\"
    )

    parsed = parse_message(message)

    assert parsed["segments"][1]["fields"][0] == [
        [["ALPHA|BETA^GAMMA~DELTA&EPSILON\\"]]
    ]


def test_parse_message_decodes_escapes_after_splitting_ordinary_delimiters():
    message = (
        "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
        "ADT^A01|12345|P|2.5\n"
        "ZXX|left^middle\\F\\right~next\\T\\part&sub|"
    )

    parsed = parse_message(message)

    assert parsed["segments"][1]["fields"][0] == [
        [
            ["left"],
            ["middle|right"],
        ],
        [
            ["next&part", "sub"],
        ],
    ]