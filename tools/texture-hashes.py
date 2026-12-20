# Vita3K emulator project
# Copyright (C) 2026 Vita3K team
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program; if not, write to the Free Software Foundation, Inc.,
# 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.
#
# This script is GPL-2.0-or-later, not MITNC-1.0 like the rest of ss-delta (README, "Licence"): the hash
# it computes, and hash_arbitrary_swizzled() and hash_unaligned_tiled() in particular, are
# translated from Vita3K's vita3k/renderer/src/texture/cache.cpp.
# The full license text is in COPYING.GPL-2.0 at the repository root.

"""Names for texture replacement, computed from the player's own game files: the hash ss-delta's
texture import ([display] custom_textures) looks each texture up by, for every texture in the game's
archives, without playing through the scenes that load it (docs/MODS.md, "Texture packs").

The import names a file by Vita3K's hash_texture_nostride (vita3k/renderer/src/texture/cache.cpp):

    (width << 16 | height | gamma << 32 | swizzle << 33) ^ XXH3_64(first mip)
                                                          (^ XXH3_64(palette) for P4/P8)

with width and height aligned to the format's block. Everything but the gamma bit is in the .gxt
header and data, and the first mip in the file is what the game uploads. The gamma bit is how the
game samples the texture at run time, which the file doesn't say, so both names are written: a
replacement for a texture the game samples with gamma on goes under its hash_gamma1 name (and, as a
DDS, in an *_SRGB format; docs/MODS.md).

Textures with a row stride in memory (non-power-of-two swizzled-arbitrary ones, like most menu
parts; linear and tiled ones that don't fill their rows or tiles) are hashed over their used part,
as Vita3K does. Linear-strided textures (their stride is set at run time) and YUV ones are listed as
skipped. Textures the game makes at run time aren't in the archives; an export
([debug] export_textures) is the only way to name those. Checked on the US game (1.30) with a
packaged mod installed: all 764 names of an export of the title, the menus and a quest are found
(528 under hash_gamma0, 236 under hash_gamma1).

usage:
  python -I tools/texture-hashes.py SOURCE [--title ID] [--no-mods] [--out DIR] [--extract]
                                    [--check EXPORT_DIR]

  SOURCE      the Vita file system with the game installed (ss-delta.ini's vita_fs, holding
              ux0/app/<title ID>), an app folder (holding resource/data/pack/mount/retail/archive),
              or a folder with archive.pk/.pkh/.pfs and archive_patch3.pk/.pkh/.pfs
  --title     PCSA00152, PCSF00532 or PCSD00079, when more than one is installed
  --no-mods   hash the game's own archive_patch3, not the one in ux0/rePatch/<title ID>/ that
              ss-delta builds from installed packaged mods (by default the archives the game reads
              with mods on are used, so a mod's textures are named as the game will see them)
  --out       output folder (default: texture-hashes); index.tsv is written there:
              member, texture, format, type, size, hash_gamma0, hash_gamma1
  --extract   also write each texture's first mip as <hash_gamma0>.dds in --out, a starting
              point to edit or upscale: swizzled and linear DXT1/3/5 as BC1/2/3, 8-bit RGBA/RGB as
              RGBA, U8 as luminance; nothing is decoded or recompressed. Other formats and layouts
              (cube maps, non-power-of-two menu parts) are only listed
  --check     an export folder ([debug] export_textures: ss-delta/textures/export/<title ID>/):
              report how many of its names this finds, and list the ones it doesn't

Needs the xxhash module (pip install xxhash). Reads the archives with tools/lspk.py. Everything it
writes is made from the player's files and stays on their machine (docs/decisions.md, D2).
"""
import argparse
import functools
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lspk  # noqa: E402

try:
    import xxhash
except ImportError:
    sys.exit('texture-hashes.py needs the xxhash module: pip install xxhash')

RETAIL = ('resource', 'data', 'pack', 'mount', 'retail')
TITLES = ('PCSA00152', 'PCSF00532', 'PCSD00079')
ARCHIVES = ('archive', 'archive_patch3')  # a member in a later one wins, as in the game

BASE_FORMAT_MASK = 0x9F000000
P4, P8 = 0x94000000, 0x95000000
YUV = (0x90000000, 0x91000000, 0x92000000)
# GXM base format -> (bits per pixel, block width, block height, name); gxm::bits_per_pixel and
# gxm::get_block_size in the fork
FORMATS = {
    0x00000000: (8, 1, 1, 'U8'), 0x01000000: (8, 1, 1, 'S8'),
    0x02000000: (16, 1, 1, 'U4U4U4U4'), 0x03000000: (16, 1, 1, 'U8U3U3U2'),
    0x04000000: (16, 1, 1, 'U1U5U5U5'), 0x05000000: (16, 1, 1, 'U5U6U5'),
    0x06000000: (16, 1, 1, 'S5S5U6'), 0x07000000: (16, 1, 1, 'U8U8'),
    0x08000000: (16, 1, 1, 'S8S8'), 0x09000000: (16, 1, 1, 'U16'),
    0x0A000000: (16, 1, 1, 'S16'), 0x0B000000: (16, 1, 1, 'F16'),
    0x0C000000: (32, 1, 1, 'U8U8U8U8'), 0x0D000000: (32, 1, 1, 'S8S8S8S8'),
    0x0E000000: (32, 1, 1, 'U2U10U10U10'), 0x0F000000: (32, 1, 1, 'U16U16'),
    0x10000000: (32, 1, 1, 'S16S16'), 0x11000000: (32, 1, 1, 'F16F16'),
    0x12000000: (32, 1, 1, 'F32'), 0x13000000: (32, 1, 1, 'F32M'),
    0x14000000: (32, 1, 1, 'X8S8S8U8'), 0x15000000: (32, 1, 1, 'X8U24'),
    0x17000000: (32, 1, 1, 'U32'), 0x18000000: (32, 1, 1, 'S32'),
    0x19000000: (32, 1, 1, 'SE5M9M9M9'), 0x1A000000: (32, 1, 1, 'F11F11F10'),
    0x1B000000: (64, 1, 1, 'F16F16F16F16'), 0x1C000000: (64, 1, 1, 'U16U16U16U16'),
    0x1D000000: (64, 1, 1, 'S16S16S16S16'), 0x1E000000: (64, 1, 1, 'F32F32'),
    0x1F000000: (64, 1, 1, 'U32U32'),
    0x80000000: (2, 8, 4, 'PVRT2BPP'), 0x81000000: (4, 4, 4, 'PVRT4BPP'),
    0x82000000: (2, 8, 4, 'PVRTII2BPP'), 0x83000000: (4, 4, 4, 'PVRTII4BPP'),
    0x85000000: (4, 4, 4, 'UBC1'), 0x86000000: (8, 4, 4, 'UBC2'), 0x87000000: (8, 4, 4, 'UBC3'),
    0x88000000: (4, 4, 4, 'UBC4'), 0x89000000: (4, 4, 4, 'SBC4'),
    0x8A000000: (8, 4, 4, 'UBC5'), 0x8B000000: (8, 4, 4, 'SBC5'),
    P4: (4, 4, 4, 'P4'), P8: (8, 1, 1, 'P8'),
    0x98000000: (24, 1, 1, 'U8U8U8'), 0x99000000: (24, 1, 1, 'S8S8S8'),
    0x9A000000: (32, 1, 1, 'U2F10F10F10'),
}
SWIZZLED, CUBE, LINEAR, TILED = 0x00000000, 0x40000000, 0x60000000, 0x80000000
SWIZZLED_ARBITRARY, LINEAR_STRIDED, CUBE_ARBITRARY = 0xA0000000, 0xC0000000, 0xE0000000
TYPES = {SWIZZLED: 'swizzled', CUBE: 'cube', LINEAR: 'linear', TILED: 'tiled',
         SWIZZLED_ARBITRARY: 'swizzled-arbitrary', LINEAR_STRIDED: 'linear-strided',
         CUBE_ARBITRARY: 'cube-arbitrary'}


def align(v, a):
    return (v + a - 1) // a * a


def pot(v):
    return v & (v - 1) == 0


def textures(data):
    """Yield (index in the file, (data offset, data size, type, format, width, height), palette
    bytes or None) for each texture of a GXT file (v3: 32-byte header, 32-byte texture records, then
    data; P4 palettes, then P8 ones, at the end of the data), or raise ValueError."""
    if data[:4] != b'GXT\0':
        raise ValueError('not GXT')
    version, count, data_off, data_size, p4_count, p8_count = struct.unpack_from('<6I', data, 4)
    if version != 0x10000003:
        raise ValueError(f'GXT version {version:#x} (only 0x10000003 is read)')
    palettes = data_off + data_size - p4_count * 64 - p8_count * 1024
    for i in range(count):
        off, size, pal, _flags, ttype, fmt, w, h = struct.unpack_from('<IIiIIIHH', data, 0x20 + i * 0x20)
        base = fmt & BASE_FORMAT_MASK
        palette = None
        if base == P4 and 0 <= pal < p4_count:
            palette = data[palettes + pal * 64:palettes + pal * 64 + 64]
        elif base == P8 and 0 <= pal < p8_count:
            start = palettes + p4_count * 64 + pal * 1024
            palette = data[start:start + 1024]
        yield i, (off, size, ttype, fmt, w, h), palette


def next_pot(v):
    return 1 << (v - 1).bit_length() if v > 1 else 1


class ShortData(Exception):
    """A read past the texture's own data (its GXT record's size)."""


def take(payload, pos, n):
    """n bytes of payload at pos, which must hold them."""
    if pos < 0 or pos + n > len(payload):
        raise ShortData(pos + n)
    return payload[pos:pos + n]


def hash_arbitrary_swizzled(state, payload, pos, width, height, tex_width, tex_height, tex_size):
    """Vita3K's hash_arbitrary_swizzled: the used part of a non-power-of-two swizzled texture, by
    quarters of its power-of-two square, in memory order."""
    if width >= tex_width and height >= tex_height:
        state.update(take(payload, pos, tex_size))
        return
    bw, bh, size = tex_width // 2, tex_height // 2, tex_size // 4
    hash_arbitrary_swizzled(state, payload, pos, width, height, bw, bh, size)
    if height > bh:
        hash_arbitrary_swizzled(state, payload, pos + size, width, height - bh, bw, bh, size)
    if width > bw:
        hash_arbitrary_swizzled(state, payload, pos + 2 * size, width - bw, height, bw, bh, size)
    if height > bh and width > bw:
        hash_arbitrary_swizzled(state, payload, pos + 3 * size, width - bw, height - bh, bw, bh, size)


def hash_unaligned_tiled(state, payload, width, height, block_height, bpp):
    """Vita3K's hash_unaligned_tiled: the used part of 32x32 tiles."""
    pos = 0
    wd, hd = width // 32 * 32, height // 32 * 32
    tile_block_lines = 32 // block_height
    total_line = 32 * block_height * bpp // 8
    if width == wd:
        n = width * hd * bpp // 8
        state.update(take(payload, pos, n))
        pos += n
    else:
        filled = wd * 32 * bpp // 8
        end_used = (width & 31) * block_height * bpp // 8
        for _ in range(hd // 32):
            state.update(take(payload, pos, filled))
            pos += filled
            for _ in range(tile_block_lines):
                state.update(take(payload, pos, end_used))
                pos += total_line
    if height == hd:
        return
    tile, used = 32 * 32 * bpp // 8, 32 * (height & 31) * bpp // 8
    for _ in range(wd // 32):
        state.update(take(payload, pos, used))
        pos += tile
    if width == wd:
        return
    end_used = (width & 31) * block_height * bpp // 8
    for _ in range((height & 31) // block_height):
        state.update(take(payload, pos, end_used))
        pos += total_line


def texture_hashes(data, info, palette):
    """(format name, type name, w, h, hash gamma 0, hash gamma 1, first mip bytes), or a reason
    string when Vita3K hashes this texture another way (or this can't)."""
    off, size, ttype, fmt, w, h = info
    base = fmt & BASE_FORMAT_MASK
    tname = TYPES.get(ttype, f'type {ttype:#x}')
    if base in YUV:
        return 'YUV'
    if base not in FORMATS:
        return f'format {fmt:#x}'
    bpp, bw, bh, name = FORMATS[base]
    aw, ah = align(w, bw), align(h, bh)
    if base == P4:
        bw, bh = 2, 1  # as Vita3K sets them after aligning, for the strided paths
    if base in (P4, P8) and (palette is None or len(palette) != (64 if base == P4 else 1024)):
        return 'palette not found'
    if ttype == LINEAR_STRIDED:
        return 'linear-strided (its stride is set at run time)'
    stride = aw
    if ttype in (SWIZZLED_ARBITRARY, CUBE_ARBITRARY):
        contiguous = pot(aw) and pot(ah)
    elif ttype == LINEAR:
        stride = align(aw, 8)
        contiguous = stride == aw
    elif ttype == TILED:
        stride = align(aw, 32)
        contiguous = aw % 32 == 0 and ah % 32 == 0
    else:
        contiguous = True
    # reads stay inside the texture's own data, as its record gives it
    if off + size > len(data):
        return 'record past the end of the file'
    payload = data[off:off + size]
    n = aw * ah * bpp // 8
    try:
        if contiguous:
            first = take(payload, 0, n)
            digest = xxhash.xxh3_64_intdigest(first)
        else:
            state = xxhash.xxh3_64()
            if ttype == LINEAR:
                row, step = aw * bh * bpp // 8, stride * bh * bpp // 8
                for y in range(ah // bh):
                    state.update(take(payload, y * step, row))
            elif ttype == TILED:
                hash_unaligned_tiled(state, payload, aw, ah, bh, bpp)
            else:
                tw, th = next_pot(aw), next_pot(ah)
                hash_arbitrary_swizzled(state, payload, 0, aw, ah, tw, th, tw * th * bpp // 8)
            digest = state.intdigest()
            first = None  # not one block of memory: not extracted
    except ShortData:
        return 'short data (its record holds fewer bytes than its first mip)'
    swizzle = (fmt & 0x7000) >> 12
    key = ((aw << 16) & 0xFFFFFFFF) | ah | swizzle << 33
    if palette is not None:
        key ^= xxhash.xxh3_64_intdigest(palette)
    h0 = key ^ digest  # gamma off; the gamma bit is OR-ed in before the XORs, so on is bit 32 flipped
    return name, tname, w, h, h0, h0 ^ 1 << 32, first


# --- --extract: the first mip as a DDS, unswizzled, not decoded ---

@functools.lru_cache(maxsize=4)
def morton_index(gw, gh):
    """For a power-of-two gw x gh grid stored in Vita's swizzled order (Morton over the square part,
    y on the even bits, then the longer side's remaining bits): index[y * gw + x] = position in the
    file. The same order Vita3K's swizzle code reads."""
    k = min(gw, gh).bit_length() - 1
    spread = [0] * (1 << k)
    for v in range(1 << k):
        s = 0
        for bit in range(k):
            s |= ((v >> bit) & 1) << (2 * bit)
        spread[v] = s
    mask = (1 << k) - 1
    xs = [(((x >> k) << (2 * k)) if gw >= gh else 0) | (spread[x & mask] << 1) for x in range(gw)]
    out = []
    for y in range(gh):
        ys = ((((y >> k) << (2 * k)) if gh > gw else 0) | spread[y & mask])
        out.extend(x | ys for x in xs)
    return tuple(out)


def unswizzle(first, gw, gh, unit):
    """Rows of `unit`-byte elements in the file's swizzled order -> linear rows (None unless both
    sides of the grid are powers of two)."""
    if not (pot(gw) and pot(gh)):
        return None
    order = morton_index(gw, gh)
    return b''.join(first[i * unit:(i + 1) * unit] for i in order)


# U8U8U8U8 component swizzles: byte order in memory -> R, G, B, A (and alpha forced for 1xxx/xxx1)
RGBA_ORDER = {0: (0, 1, 2, 3), 1: (2, 1, 0, 3), 2: (3, 2, 1, 0), 3: (1, 2, 3, 0),
              4: (0, 1, 2, None), 5: (2, 1, 0, None), 6: (3, 2, 1, None), 7: (1, 2, 3, None)}


def dds_header(w, h, pixel_format, linear_size):
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x80000  # caps, height, width, pixel format, linear size
    return b'DDS ' + struct.pack('<7I', 124, flags, h, w, linear_size, 0, 1) + b'\0' * 44 + \
        pixel_format + struct.pack('<5I', 0x1000, 0, 0, 0, 0)


def to_dds(name, ttype, w, h, first, fmt):
    """DDS bytes for the first mip, or None for a format or layout this doesn't write."""
    if ttype not in (SWIZZLED, LINEAR):
        return None
    swizzle = (fmt & 0x7000) >> 12
    if name in ('UBC1', 'UBC2', 'UBC3'):
        unit = 8 if name == 'UBC1' else 16
        gw, gh = align(w, 4) // 4, align(h, 4) // 4
        payload = unswizzle(first, gw, gh, unit) if ttype == SWIZZLED else first
        if payload is None:
            return None
        fourcc = {'UBC1': b'DXT1', 'UBC2': b'DXT3', 'UBC3': b'DXT5'}[name]
        pf = struct.pack('<II4s5I', 32, 0x4, fourcc, 0, 0, 0, 0, 0)
        return dds_header(w, h, pf, len(payload)) + payload
    if name in ('U8U8U8U8', 'U8U8U8'):
        size = 4 if name == 'U8U8U8U8' else 3
        pixels = unswizzle(first, w, h, size) if ttype == SWIZZLED else first
        if pixels is None:
            return None
        if size == 4:
            order = RGBA_ORDER[swizzle]
        else:
            order = (2, 1, 0, None) if swizzle == 1 else (0, 1, 2, None)
        out = bytearray(w * h * 4)
        for c, src in enumerate(order):
            out[c::4] = pixels[src::size] if src is not None else b'\xff' * (w * h)
        pf = struct.pack('<II4s5I', 32, 0x41, b'\0\0\0\0', 32, 0xFF, 0xFF00, 0xFF0000, 0xFF000000)
        return dds_header(w, h, pf, w * 4) + bytes(out)
    if name == 'U8':
        pixels = unswizzle(first, w, h, 1) if ttype == SWIZZLED else first
        if pixels is None:
            return None
        pf = struct.pack('<II4s5I', 32, 0x20000, b'\0\0\0\0', 8, 0xFF, 0, 0, 0)
        return dds_header(w, h, pf, w) + pixels
    return None


# --- the game's archives ---

def find_retail(source, title):
    """(app retail folder, rePatch retail folder or None, title) for SOURCE."""
    def has_archive(d):
        return os.path.isfile(os.path.join(d, 'archive.pkh'))

    if has_archive(source):
        return source, None, None
    if has_archive(os.path.join(source, *RETAIL)):
        return os.path.join(source, *RETAIL), None, None
    installed = [t for t in TITLES if has_archive(os.path.join(source, 'ux0', 'app', t, *RETAIL))]
    if title:
        if title not in installed:
            sys.exit(f'{title} is not installed in {source}')
        installed = [title]
    if not installed:
        sys.exit(f'no Soul Sacrifice Delta archive in {source} (a Vita file system, an app folder or an archive folder)')
    if len(installed) > 1:
        sys.exit(f'{" and ".join(installed)} are installed in {source}: pick one with --title')
    t = installed[0]
    return (os.path.join(source, 'ux0', 'app', t, *RETAIL),
            os.path.join(source, 'ux0', 'rePatch', t, *RETAIL), t)


def archive_file(app, repatch, archive, ext):
    """The file the game reads for archive + ext: rePatch's copy when it has one (the game takes
    rePatch's files one by one, so an archive's .pkh and .pk may come from different folders), the
    app's otherwise; None when neither has it."""
    for folder in ([repatch] if repatch else []) + [app]:
        path = os.path.join(folder, archive + ext)
        if os.path.isfile(path):
            return path
    return None


def members(app, repatch):
    """({path hash: (.pk file, .pkh entry, name)} for every member the game reads, [(.pkh, .pk)]).
    The .pfs trees (rePatch's and the app's) name the members; ss-delta's merge of packaged mods
    writes no .pfs, so members only a merged archive has are named by their path hash (#XXXXXXXX)."""
    names = {}
    for a in ARCHIVES:
        for pfs in {archive_file(app, repatch, a, '.pfs'), archive_file(app, None, a, '.pfs')}:
            if pfs:
                with open(pfs, 'rb') as f:
                    for p in lspk.read_tree(f.read()):
                        names[lspk.path_hash(p)] = p
    chosen, sources = {}, []
    for a in ARCHIVES:
        pkh, pk = archive_file(app, repatch, a, '.pkh'), archive_file(app, repatch, a, '.pk')
        if not pkh or not pk:
            continue
        sources.append((pkh, pk))
        with open(pkh, 'rb') as f:
            index = lspk.read_index(f.read())
        for h, entry in index.items():
            chosen[h] = (pk, entry, names.get(h, f'#{h:08X}'))
    return chosen, sources


def read_entry(handles, pk, entry):
    off, size, csize = entry
    f = handles.get(pk)
    if f is None:
        f = handles[pk] = open(pk, 'rb')
    f.seek(off)
    data = f.read(csize or size)
    if csize:
        data = zlib.decompress(data)
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source')
    ap.add_argument('--title', choices=TITLES)
    ap.add_argument('--no-mods', action='store_true')
    ap.add_argument('--out', default='texture-hashes')
    ap.add_argument('--extract', action='store_true')
    ap.add_argument('--check')
    a = ap.parse_args()

    app, repatch, title = find_retail(a.source, a.title)
    if a.no_mods:
        repatch = None
    chosen, sources = members(app, repatch)
    for pkh, pk in sources:
        print(f'archive: {pkh}' + ('' if os.path.dirname(pkh) == os.path.dirname(pk) else f' (data: {pk})'))
    os.makedirs(a.out, exist_ok=True)

    rows, skipped, written, handles = [], {}, 0, {}
    seen = set()
    for h in sorted(chosen, key=lambda k: chosen[k][2].lower()):
        pk, entry, name = chosen[h]
        known = not name.startswith('#')
        if known and not name.lower().endswith(('.gxt', '.mxt')):
            continue
        try:
            data = read_entry(handles, pk, entry)
        except (OSError, zlib.error) as e:  # a damaged member: report it, go on
            reason = f'unreadable member ({e.__class__.__name__})'
            skipped[reason] = skipped.get(reason, 0) + 1
            continue
        if data[:4] != b'GXT\0':
            if known:
                reason = 'empty member' if not data else 'not GXT'
                skipped[reason] = skipped.get(reason, 0) + 1
            continue
        try:
            texs = list(textures(data))
        except (ValueError, struct.error) as e:
            skipped[str(e)] = skipped.get(str(e), 0) + 1
            continue
        for i, info, palette in texs:
            r = texture_hashes(data, info, palette)
            if isinstance(r, str):
                skipped[r] = skipped.get(r, 0) + 1
                continue
            fname, tname, w, h0w, h0, h1, first = r
            s0, s1 = f'{h0:016X}', f'{h1:016X}'
            rows.append(f'{name}\t{i}\t{fname}\t{tname}\t{w}x{h0w}\t{s0}\t{s1}')
            if a.extract and first is not None and s0 not in seen:
                dds = to_dds(fname, info[2], w, h0w, first, info[3])
                if dds is not None:
                    with open(os.path.join(a.out, s0 + '.dds'), 'wb') as f:
                        f.write(dds)
                    written += 1
            seen.add(s0)
    for f in handles.values():
        f.close()

    with open(os.path.join(a.out, 'index.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('member\ttexture\tformat\ttype\tsize\thash_gamma0\thash_gamma1\n')
        f.write(''.join(r + '\n' for r in rows))
    names = {r.split('\t')[5] for r in rows} | {r.split('\t')[6] for r in rows}
    print(f'{len(rows)} textures ({len(seen)} distinct){" of " + title if title else ""} -> '
          f'{os.path.join(a.out, "index.tsv")}')
    if written:
        print(f'{written} written as DDS in {a.out}')
    for reason, n in sorted(skipped.items(), key=lambda kv: -kv[1]):
        print(f'  skipped {n}: {reason}')

    if a.check:
        exported = sorted({os.path.splitext(n)[0].upper() for n in os.listdir(a.check)
                           if n.lower().endswith(('.png', '.dds'))})
        missing = [n for n in exported if n not in names]
        print(f'{a.check}: {len(exported)} exported, {len(exported) - len(missing)} found '
              f'({len(exported) and 100 * (len(exported) - len(missing)) // len(exported)} %); '
              f'{len(missing)} not in the archives (made by the game at run time, or skipped above)')
        for n in missing:
            print(f'  {n}')


if __name__ == '__main__':
    main()
