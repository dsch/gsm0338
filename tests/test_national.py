import pytest

from gsm0338 import SINGLE_SHIFT_CHARACTER_SET_SPANISH, Codec


@pytest.mark.parametrize(
    "language, text, encoded",
    [
        (0x01, "ŞĞç", b"\x1c\x0b\x60"),
        (0x02, "AÁ", b"A\x1b\x41"),
        (0x03, "êΘ", b"\x04\x1b\x19"),
        (0x04, "ক০", b"\x15\x1b\x19"),
        (0x05, "ક૦", b"\x15\x1b\x1c"),
        (0x06, "क०", b"\x15\x1b\x1c"),
        (0x07, "ಕಡ೦", b"\x15\x24\x1b\x1c"),
        (0x08, "ക൦", b"\x15\x1b\x1c"),
        (0x09, "କ୦", b"\x15\x1b\x1c"),
        (0x0A, "ਕ੭", b"\x15\x1b\x23"),
        (0x0B, "க௮௯", b"\x15\x1b\x24\x1b\x25"),
        (0x0C, "క౬౭", b"\x15\x1b\x22\x1b\x23"),
        (0x0D, "ا۰", b"\x00\x1b\x1c"),
    ],
)
def test_national_language_tables(language, text, encoded):
    codec = Codec.from_language_ids(locking_shift=language, single_shift=language)
    assert codec.encode(text) == (encoded, len(text))
    assert codec.decode(encoded) == (text, len(encoded))


def test_independent_language_ids():
    turkish = Codec.from_language_ids(single_shift=1)
    assert turkish.encode("ØĞØ") == (b"\x0b\x1b\x47\x0b", 3)
    assert turkish.decode(b"\x0b\x1b\x47\x0b") == ("ØĞØ", 4)

    mixed = Codec.from_language_ids(locking_shift=1, single_shift=2)
    assert mixed.encode("ĞÁĞ") == (b"\x0b\x1b\x41\x0b", 3)
    assert mixed.decode(b"\x0b\x1b\x41\x0b") == ("ĞÁĞ", 4)
    assert Codec().decode(b"\x0b") == ("Ø", 1)


def test_locking_only_uses_the_default_extension():
    codec = Codec.from_language_ids(locking_shift=6)
    assert codec.decode(b"\x15\x1b\x65") == ("क€", 3)
    with pytest.raises(UnicodeEncodeError):
        codec.encode("A")


@pytest.mark.parametrize("reserved", [None, 0, 14, 255])
def test_reserved_identifiers_fall_back_independently(reserved):
    codec = Codec.from_language_ids(locking_shift=reserved, single_shift=2)
    assert codec.encode("Øá") == Codec(
        single_shift_decode_map=SINGLE_SHIFT_CHARACTER_SET_SPANISH
    ).encode("Øá")
    codec = Codec.from_language_ids(locking_shift=1, single_shift=reserved)
    assert codec.encode("Ğ{") == (b"\x0b\x1b\x28", 2)


def test_overlapping_characters_prefer_the_locking_table():
    codec = Codec(single_shift_decode_map={0x41: "LATIN CAPITAL LETTER A"})
    assert codec.decode(b"A\x1bA") == ("AA", 3)
    assert codec.encode("A") == (b"A", 1)


def test_duplicate_positions_remain_decodable():
    codec = Codec.from_language_ids(locking_shift=6, single_shift=6)
    assert codec.decode(b"\x1b\x0b\x1b\x18\x1b\x13\x1b\x15") == ("**¡¡", 8)
    assert codec.encode("*¡") == (b"\x1b\x0b\x1b\x13", 2)


def test_undefined_positions_use_the_existing_error_handlers():
    codec = Codec.from_language_ids(locking_shift=7, single_shift=12)
    with pytest.raises(UnicodeDecodeError):
        codec.decode(b"\x00")
    assert codec.decode(b"\x00\x15\x1b\x65", "replace") == ("\ufffdಕ\ufffd", 4)
    assert codec.decode(b"\x00\x15\x1b\x65", "ignore") == ("ಕ", 4)
    assert codec.encode("ಕ🙂", "replace") == (b"\x15?", 2)
