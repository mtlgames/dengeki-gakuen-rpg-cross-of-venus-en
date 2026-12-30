"""The game's three picture formats: .iba (animated textured quads), .bpg (meta-tiled 8bpp) and .ebp (linear bitmap).

A picture is a list of frames; a frame is a numpy array of raw pixel values (palette index, plus alpha bits in the
A3I5/A5I3 textures). `rgba(i)` shows a frame, `set_rgba(i, image)` maps a drawn one onto the frame's own palette, and
`save()` rebuilds the file. Saving retiles the texture, so a rebuilt file differs in bytes but shows the same pixels
(`python -X utf8 tools/gfx.py [pack]` proves it for every picture in the cart).
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BPP = {1: 8, 2: 2, 3: 4, 4: 8, 6: 8}  # iba texture format -> bits per pixel
A3I5, A5I3 = 1, 6


def rgb555(raw):
    v = np.frombuffer(raw, "<u2").astype(int)
    c = np.stack([v & 31, v >> 5 & 31, v >> 10 & 31], -1)
    return (c << 3 | c >> 2).astype(np.uint8)


def unpack(raw, bpp, w, h):
    a = np.frombuffer(raw, np.uint8)
    if bpp < 8:
        a = np.stack([a >> s & (1 << bpp) - 1 for s in range(0, 8, bpp)], -1).ravel()
    a = a[:w*h]
    return np.pad(a, (0, w*h - len(a))).reshape(h, w)  # the file leaves out unused rows at the bottom


def repack(a, bpp):
    a = a.ravel()
    if bpp == 8:
        return a.tobytes()
    n = 8 // bpp
    a = a.reshape(-1, n)
    return sum((a[:, i].astype(np.uint8) << i*bpp) for i in range(n)).astype(np.uint8).tobytes()


class Picture:
    """frames: raw pixel arrays; palette(i): that frame's colours."""

    def rgba(self, i=0):
        raw, pal = self.frames[i], self.palette(i)
        index, alpha = self.split(raw)
        rgb = np.vstack([pal, np.zeros((256 - len(pal), 3), np.uint8)])[index]
        return np.dstack([rgb, alpha])

    def split(self, raw):
        return raw, np.where(raw == 0, 0, 255).astype(np.uint8)

    def set_rgba(self, i, image):
        """Draw `image` (h x w x 4) into frame i. Pixels equal to what was there keep their exact index."""
        image = np.asarray(image, np.uint8)
        old, out = self.rgba(i), self.frames[i].copy()
        if image.shape != old.shape:
            raise ValueError(f"picture is {old.shape[1]}x{old.shape[0]}, new one {image.shape[1]}x{image.shape[0]}")
        same = (image == old).all(-1) | ((image[..., 3] == 0) & (old[..., 3] == 0))
        if not same.all():
            out[~same] = self.join(image[~same], self.palette(i))
        self.frames[i] = out

    first = 1  # index 0 is transparent

    def nearest(self, rgb, pal):
        table = pal[self.first:].astype(int)
        colours, where = np.unique(rgb, axis=0, return_inverse=True)
        out = np.empty(len(colours), np.uint8)
        for i in range(0, len(colours), 4096):
            d = colours[i:i+4096, None].astype(int) - table[None]
            out[i:i+4096] = (d*d*(3, 6, 1)).sum(-1).argmin(1) + self.first
        return out[where.ravel()]

    def join(self, rgba, pal):
        return np.where(rgba[:, 3] < 128, 0, self.nearest(rgba[:, :3], pal)).astype(np.uint8)


class Iba(Picture):
    old = None  # the original frames' tiles; None: any tile may be stored mirrored

    def __init__(self, data):
        self.fmt, count, colours, pals, w, h, meta, tex, labels, _ = struct.unpack_from("<BBBBHHIIHH", data)
        self.bpp, self.colours, self.old_size = BPP[self.fmt], colours + 1, tex
        self.first = 0 if self.fmt in (A3I5, A5I3) else 1
        p = 0x14
        for _ in range(labels):
            p = p + 4 + struct.unpack_from("<H", data, p + 2)[0] + 3 & ~3
        self.labels, self.nlabels = data[0x14:p], labels
        size = self.colours * 2
        self.pals = [data[p+i*size:p+(i+1)*size] for i in range(pals)]
        p += size * pals
        atlas = unpack(data[p+meta:p+meta+tex], self.bpp, w, h)
        self.heads, self.frames = [], []
        end = p + meta
        for _ in range(count):
            head = data[p:p+24]
            groups, (fw, fh) = struct.unpack_from("<H", head)[0], head[6:8]
            p += 24
            frame = np.zeros((fh*8, fw*8), np.uint8)
            for _ in range(groups):
                gx, gy, n = data[p:p+3]
                for i in range(n):
                    pos, word = struct.unpack_from("<BH", data, p + 3 + i*3)
                    u, v, k = (word >> 14 | (word & 15) << 2)*8, (word >> 8 & 63)*8, (word >> 4 & 7)*8 + 8
                    strip = atlas[v:v+8, u:u+k]
                    if pos & 0x80:
                        strip = strip[:, ::-1]
                    if pos & 0x40:
                        strip = strip[::-1]
                    x, y = gx*64 + (pos >> 3 & 7)*8, gy*64 + (pos & 7)*8
                    room = frame[y:y+8, x:x+k]
                    room[:] = strip[:room.shape[0], :room.shape[1]]
                p += 3 + n*3 + 3 & ~3
            self.heads.append(head)
            self.frames.append(frame)
        if p != end:
            raise ValueError(f"pattern data ends at {p:#x}, not {end:#x}")
        self.old = {f[y:y+8, x:x+8].tobytes() for f in self.frames
                    for y in range(0, f.shape[0], 8) for x in range(0, f.shape[1], 8)}

    def palette(self, i):
        return rgb555(self.pals[min(self.heads[i][4], len(self.pals) - 1)])

    def split(self, raw):
        if self.fmt == A3I5:
            a = raw >> 5
            return raw & 31, ((a.astype(int) << 5 | a << 2 | a >> 1) & 255).astype(np.uint8)
        if self.fmt == A5I3:
            a = raw >> 3
            return raw & 7, ((a.astype(int) << 3 | a >> 2) & 255).astype(np.uint8)
        return super().split(raw)

    def join(self, rgba, pal):
        shift = {A3I5: 5, A5I3: 3}.get(self.fmt)
        if shift:
            return (self.nearest(rgba[:, :3], pal) | rgba[:, 3] >> shift << shift).astype(np.uint8)
        return super().join(rgba, pal)

    def strips(self, frame, tiles, at):
        """[(group x, group y, [(position byte, cell, length)])] for one frame; new tiles join `tiles`."""
        h, w = frame.shape
        visible = self.split(frame)[1] > 0
        groups = []

        def longest(row, x):
            best = (0, 0)
            for a in at.get(row[x], ()):
                n = 1
                while x + n < len(row) and a + n < len(tiles) and tiles[a+n] == row[x+n]:
                    n += 1
                best = max(best, (n, a))
            return best

        for gy in range(0, h, 64):
            for gx in range(0, w, 64):
                quads = []
                for y in range(gy, min(gy + 64, h), 8):
                    row = [frame[y:y+8, x:x+8].tobytes() if visible[y:y+8, x:x+8].any() else None
                           for x in range(gx, min(gx + 64, w), 8)]
                    x = 0
                    while x < len(row):
                        if row[x] is None:
                            x += 1
                            continue
                        pos = x << 3 | (y - gy) // 8
                        n, cell = longest(row, x)
                        if not n:
                            n, cell, flip = 1, *self.cell(row[x], tiles, at)
                            pos |= flip
                        if quads and not (pos | quads[-1][0]) & 0xc0:
                            p, c, k = quads[-1]
                            if p + 8*k == pos and c + k == cell and k + n <= 8:
                                quads[-1] = p, c, k + n
                                x += n
                                continue
                        quads.append((pos, cell, n))
                        x += n
                if quads:
                    groups.append((gx//64, gy//64, quads))
        return groups

    def cell(self, tile, tiles, at):
        a = np.frombuffer(tile, np.uint8).reshape(8, 8)
        # The hardware draws a mirrored tile a pixel off (the originals show it too), so no new lettering is mirrored.
        for flip, b in ((0x80, a[:, ::-1]), (0x40, a[::-1]), (0xc0, a[::-1, ::-1])) if self.old is None or tile in self.old else ():
            if b.tobytes() in at:
                return at[b.tobytes()][0], flip
        tiles.append(tile)
        at[tile] = [len(tiles) - 1]
        return len(tiles) - 1, 0

    def save(self):
        """Store each distinct tile once (also mirrored), in reading order, and draw frames from runs of up to 8."""
        tiles, at = [], {}
        plans = [self.strips(frame, tiles, at) for frame in self.frames]
        # The smallest texture in bytes, then the squarest, whose sides are powers of two.
        options = []
        for w in (8, 16, 32, 64, 128, 256, 512):
            rows = max(1, -(-len(tiles) // (w//8))) * 8
            h = max(8, 1 << (rows - 1).bit_length())
            if h <= 512:
                options.append((w*rows, abs(w - h), w, h, rows))
        if not options:
            raise ValueError("picture needs more than a 512x512 texture")
        _, _, w, h, rows = min(options)
        across = w // 8
        atlas = np.zeros((rows, w), np.uint8)
        for cell, tile in enumerate(tiles):
            y, x = divmod(cell, across)
            atlas[y*8:y*8+8, x*8:x*8+8] = np.frombuffer(tile, np.uint8).reshape(8, 8)
        meta = b""
        for head, groups in zip(self.heads, plans):
            meta += struct.pack("<H", len(groups)) + head[2:]
            for gx, gy, quads in groups:
                pieces = []
                for pos, cell, n in quads:
                    while n:  # a run that passes the texture's right edge becomes two
                        v, u = divmod(cell, across)
                        k = min(n, across - u)
                        pieces.append(struct.pack("<BH", pos, (u & 3) << 14 | v << 8 | (k - 1) << 4 | u >> 2))
                        pos, cell, n = pos + 8*k if n > k else pos, cell + k, n - k
                part = bytes([gx, gy, len(pieces)]) + b"".join(pieces)
                meta += part + bytes(-len(part) % 4)
        texture = repack(atlas, self.bpp)
        self.new_size = len(texture)
        head = struct.pack("<BBBBHHIIHH", self.fmt, len(self.frames), self.colours - 1, len(self.pals), w, h,
                           len(meta), len(texture), self.nlabels, 0)
        return head + self.labels + b"".join(self.pals) + meta + texture


class Bpg(Picture):
    def __init__(self, data):
        self.head = data[:16]
        colours, _, w, h, bw, bh = struct.unpack_from("<HHHHHH", data, 4)
        self.pal = data[16:16+colours*2]
        self.order = np.empty((h, w), int)
        n = 0
        for by in range(0, h, bh):
            for bx in range(0, w, bw):
                for ty in range(by, by + bh, 8):
                    for tx in range(bx, bx + bw, 8):
                        self.order[ty:ty+8, tx:tx+8] = np.arange(n, n + 64).reshape(8, 8)
                        n += 64
        self.frames = [np.frombuffer(data, np.uint8, n, 16 + colours*2)[self.order]]
        self.tail = data[16+colours*2+n:]

    def palette(self, i):
        return rgb555(self.pal)

    def save(self):
        flat = np.empty(self.order.size, np.uint8)
        flat[self.order.ravel()] = self.frames[0].ravel()
        return self.head + self.pal + flat.tobytes() + self.tail


class Ebp(Picture):
    def __init__(self, data):
        w, h, bpp = struct.unpack_from("<III", data)
        self.head, self.bpp = data[:0x4c], 4 if bpp == 4 else 8
        self.frames = [unpack(data[0x4c:], self.bpp, w, h)]
        self.tail = data[0x4c + w*h*self.bpp//8:]

    def palette(self, i):
        return np.frombuffer(self.head, np.uint8, 64, 12).reshape(16, 4)[:, :3]

    def save(self):
        return self.head + repack(self.frames[0], self.bpp) + self.tail


def load(name, data):
    return {"iba": Iba, "bpg": Bpg, "ebp": Ebp}[name.rsplit(".", 1)[-1]](data)


def prove(job):
    """Load, save and reload each picture of one pack: every frame must show the same pixels."""
    from pack import unpack_archive
    path, raw = job
    done, grown = 0, []
    for name, data in unpack_archive(raw):
        if name.endswith((".iba", ".bpg", ".ebp")):
            old = load(name, data)
            new = load(name, old.save())
            for i in range(len(old.frames)):
                a, b = old.rgba(i), new.rgba(i)
                seen = a[..., 3] > 0
                if not np.array_equal(a[..., 3], b[..., 3]) or not np.array_equal(a[seen], b[seen]):
                    raise ValueError(f"{path}::{name} frame {i} changed")
            done += 1
            if isinstance(old, Iba) and old.new_size > old.old_size:
                grown.append((old.new_size - old.old_size, f"{path}::{name}"))
    return done, grown


def main():
    from build import SOURCE
    import ndspy.rom
    rom = ndspy.rom.NintendoDSRom(SOURCE.read_bytes())
    jobs = [(rom.filenames.filenameOf(i), bytes(f)) for i, f in enumerate(rom.files)]
    jobs = sorted((j for j in jobs if j[0].endswith(".pack")), key=lambda j: -len(j[1]))
    if len(sys.argv) > 1:
        jobs = [j for j in jobs if sys.argv[1] in j[0]]
    with ProcessPoolExecutor(8) as pool:
        totals = list(pool.map(prove, jobs))
    grown = sorted((g for t in totals for g in t[1]), reverse=True)
    print(f"{sum(t[0] for t in totals)} pictures rebuilt with the same pixels, "
          f"{len(grown)} need a larger texture than the original", *grown[:5])


if __name__ == "__main__":
    main()
