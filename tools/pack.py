"""Dengeki's .pack directory and type 2 LZSS streams (docs/re/rom_map.md)."""
from struct import pack, unpack_from


def _pad(data):
    # The writer always advances to the NEXT boundary, even if already aligned.
    data.extend(b"\xff" * (32 - len(data) % 32))


def decompress(src, size):
    """Decode one stored member, including the EOF token and alignment check."""
    if not src or src[0] >> 4 != 8:
        raise ValueError("bad LZSS tag")
    flags, mask, pos = src[0], 8, 1
    out = bytearray()
    while True:
        if not mask:
            flags, mask = src[pos], 128
            pos += 1
        if flags & mask:
            out.append(src[pos])
            pos += 1
        else:
            token = src[pos] | src[pos + 1] << 8
            pos += 2
            if token == 0xffff:
                break
            length = 2 + (token >> 12)
            distance = 4096 - (token & 4095)
            if distance > len(out):
                raise ValueError("LZSS reference precedes output")
            # Overlapping copies repeat the bytes already decoded.
            start = len(out) - distance
            chunk = out[start:start + length]
            if distance < length:
                chunk = (chunk * ((length + distance - 1) // distance))[:length]
            out.extend(chunk)
        if len(out) > size:
            raise ValueError("LZSS output exceeds declared size")
        mask >>= 1
    if len(out) != size or src[pos:] != b"\xff" * (32 - pos % 32):
        raise ValueError(f"bad LZSS size or padding ({len(out)}/{size}, {len(src)-pos} pad)")
    return bytes(out)


def compress(data):
    """Greedy longest match, with the nearest source winning ties."""
    out = bytearray(b"\x80")
    flag, mask, pos = 0, 8, 0
    while True:
        if not mask:
            flag, mask = len(out), 128
            out.append(0)
        if pos == len(data):
            out.extend(b"\xff\xff")
            _pad(out)
            return bytes(out)
        limit = min(17, len(data) - pos)
        left = max(0, pos - 4096)
        length = 1
        # rfind's end is exclusive. Allow matches starting at pos-1 to overlap.
        end = pos
        while length < limit:
            candidate = data.rfind(data[pos:pos + length + 1], left, end + length)
            if candidate < 0:
                break
            end = candidate
            length += 1
            while length < limit and data[end + length] == data[pos + length]:
                length += 1
        if length == 1:
            out[flag] |= mask
            out.append(data[pos])
        else:
            distance = pos - end
            if distance == 1 and length == 17:  # 0xffff is EOF
                length = 16
            token = ((length - 2) << 12) | (4096 - distance)
            out.append(token & 255)
            out.append(token >> 8)
        mask >>= 1
        pos += length


def unpack_archive(data):
    """Return ordered (filename, decompressed bytes) pairs."""
    magic, count, start = unpack_from(">III", data)
    if magic or start > len(data):
        raise ValueError("invalid pack header")
    entries = []
    cursor, offset = 12, start
    for _ in range(count):
        length, = unpack_from("<H", data, cursor)
        cursor += 2
        name = data[cursor:cursor + length].decode("ascii")
        cursor += length
        flags, kind, stored, size = unpack_from("<HIII", data, cursor)
        cursor += 14
        if flags or kind != 2:
            raise ValueError(f"{name}: unsupported pack flags or compression")
        try:
            payload = decompress(data[offset:offset + stored], size)
        except (IndexError, ValueError) as exc:
            raise ValueError(f"{name}: {exc}") from exc
        entries.append((name, payload))
        offset += stored
    if offset != len(data) or data[cursor:start] != b"\xff" * (32 - cursor % 32):
        raise ValueError("invalid pack layout")
    return entries


def pack_archive(entries):
    directory = bytearray(12)
    payload = bytearray()
    for name, data in entries:
        encoded = name.encode("ascii")
        stored = compress(data)
        directory.extend(pack("<H", len(encoded)))
        directory.extend(encoded)
        directory.extend(pack("<HIII", 0, 2, len(stored), len(data)))
        payload.extend(stored)
    _pad(directory)
    directory[:12] = pack(">III", 0, len(entries), len(directory))
    return bytes(directory + payload)
