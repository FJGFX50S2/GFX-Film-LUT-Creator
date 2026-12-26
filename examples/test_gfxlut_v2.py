"""Offline format tests using synthetic data only. Same terms as gfxlut_v2.py."""
import hashlib
import struct
import unittest
import zlib
from gfxlut_v2 import build_index, decode_index, validate_table, validate_name


IDENTITY = b''.join(
    struct.pack('<4H', round(r*4095/15), round(g*4095/15),
                round(b*4095/15), 0)
    for b in range(16) for g in range(16) for r in range(16)
)


class IndexTests(unittest.TestCase):
    def test_golden_identity(self):
        self.assertEqual(len(IDENTITY), 32768)
        self.assertEqual(hashlib.sha256(IDENTITY).hexdigest(),
            'fc1e1229ee62678ef931ab6bdb838647fed5ae1d61cfb453370a61e50765c122')
        self.assertEqual(zlib.crc32(IDENTITY), 0xc1651d1e)
        idx = build_index([('IDENTITY', IDENTITY)])
        self.assertEqual(len(idx), 64)
        self.assertEqual(hashlib.sha256(idx).hexdigest(),
            'bc22290b465bf95ff1922011e8149a9f9f5301270ee37b81b64c630413fd2578')
        self.assertEqual(decode_index(idx), [('IDENTITY', 0xc1651d1e, 32768)])

    def test_count_and_order(self):
        names = [f'Test{i:02}' for i in range(24)]
        idx = build_index([(name, IDENTITY) for name in names])
        self.assertEqual(len(idx), 800)
        self.assertEqual([item[0] for item in decode_index(idx)], names)
        for count in (0, 25):
            with self.assertRaises(ValueError):
                build_index([(f'Test{i:02}', IDENTITY) for i in range(count)])

    def test_names(self):
        self.assertEqual(validate_name('ABCDEFGHIJ'), 'ABCDEFGHIJ')
        for name in ('', 'ABCDEFGHIJK', ' front', 'back ', '超长', 'A\x00B', '\x7f'):
            with self.assertRaises(ValueError):
                validate_name(name)
        with self.assertRaises(ValueError):
            build_index([('Same', IDENTITY), ('sAME', IDENTITY)])

    def test_invalid_table(self):
        for bad in (IDENTITY[:-1], bytes(32769), struct.pack('<H', 4096)+IDENTITY[2:],
                    IDENTITY[:6]+b'\x01\x00'+IDENTITY[8:]):
            with self.assertRaises(ValueError):
                validate_table(bad)

    def test_corrupt_index(self):
        valid = build_index([('IDENTITY', IDENTITY)])
        bad_crc = bytearray(valid)
        bad_crc[32] ^= 1
        bad_flags = bytearray(valid)
        bad_flags[28] = 1
        for data in (valid[:-1], valid+b'\x00', bytes(bad_crc), bytes(bad_flags)):
            with self.assertRaises(ValueError):
                decode_index(data)

        # Correct record CRC, incorrect field or string padding.
        bad_reserved = bytearray(valid)
        bad_reserved[54] = 1
        bad_padding = bytearray(valid)
        bad_padding[50] = 1
        for data in (bad_reserved, bad_padding):
            struct.pack_into('<I', data, 16, zlib.crc32(data[32:]))
            with self.assertRaises(ValueError):
                decode_index(bytes(data))


if __name__ == '__main__':
    unittest.main()
