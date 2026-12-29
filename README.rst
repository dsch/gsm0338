gsm0338
=======
.. image:: http://img.shields.io/pypi/v/gsm0338.svg
   :target: https://pypi.python.org/pypi/gsm0338

.. image:: https://codecov.io/gh/dsch/gsm0338/branch/master/graphs/badge.svg
    :target: https://codecov.io/gh/dsch/gsm0338/branch/master

.. image:: http://img.shields.io/badge/license-MIT-green.svg
   :target: https://github.com/dsch/gsm0338/blob/master/LICENSE

.. image:: https://results.pre-commit.ci/badge/github/dsch/gsm0338/master.svg
   :target: https://results.pre-commit.ci/latest/github/dsch/gsm0338/master
   :alt: pre-commit.ci status

Python Codec for 3GPP TS 23.038 / ETSI GSM 03.38

.. note:: This codec doesn't cover character packing as in chapter 6.1.2 of the GSM standard.
          The byte array has already to be split into octets.

Examples
--------
Decode GSM 03.38 encoded bytes:

    >>> import gsm0338
    >>> b'\x1b(\x1b)'.decode('gsm03.38')
    u'{}'

Encode bytes in GSM 03.38:

    >>> import gsm0338
    >>> u'{}'.encode('gsm03.38')
    b'\x1b(\x1b)'


National language tables
------------------------
Use ``Codec.from_language_ids`` with the national language identifiers from
the SMS user data header. A locking shift replaces the main alphabet. A single
shift replaces the table used for one character after an escape.

    >>> from gsm0338 import Codec
    >>> turkish = Codec.from_language_ids(locking_shift=1)
    >>> turkish.encode("Ğ")
    (b'\x0b', 1)
    >>> mixed = Codec.from_language_ids(locking_shift=1, single_shift=2)
    >>> mixed.decode(b'\x0b\x1b\x41\x0b')
    ('ĞÁĞ', 4)

The IDs are 1 Turkish, 2 Spanish, 3 Portuguese, 4 Bengali, 5 Gujarati,
6 Hindi, 7 Kannada, 8 Malayalam, 9 Oriya, 10 Punjabi, 11 Tamil, 12 Telugu
and 13 Urdu. Missing or reserved IDs select the corresponding default table.
Spanish has no locking shift table and uses the default alphabet.

Encoding prefers the main alphabet when both tables contain a character.
The codec still expects unpacked data without the header. The registered
``gsm03.38`` codec always uses the default tables.


How it works
------------
The codec implements the encoding and decoding methods in the stateless codecs.Codec class.
With loading the module the codec get's automatically registered.


Mapping source
--------------
`3GPP TS 23.038 version 15.0.0 Release 15`_

The national tables follow Annex A, with the Kannada, Tamil and Telugu
code point corrections noted in `Android's GSM alphabet implementation`_.

.. _Android's GSM alphabet implementation: https://android.googlesource.com/platform/frameworks/base/+/dba8a81/telephony/java/com/android/internal/telephony/GsmAlphabet.java

.. _3GPP TS 23.038 version 15.0.0 Release 15: https://www.etsi.org/deliver/etsi_ts/123000_123099/123038/15.00.00_60/ts_123038v150000p.pdf


3GPP TS 23.038 Rel-15: Alphabets and language-specific information
http://www.3gpp.org/dynareport/23038.htm

Development
-----------
Use `Poetry <https://python-poetry.org/>`_ to install project dependencies.

    poetry install
