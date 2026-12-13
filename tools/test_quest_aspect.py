"""Compile and exercise the real quest override without a game dump.

Run python -I tools/test_quest_aspect.py in a developer shell with MSVC
or a C++20 compiler on PATH.
"""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]

HARNESS = r"""
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstring>
#include "aot_abi.h"

using armrecomp::GuestContext;
constexpr uint32_t camera = 0x1e0;
constexpr float base = 960.f / 544.f;
constexpr uint32_t capability = 0x41535031u;
std::array<uint32_t, 256> words{};
float requested;
unsigned calls;
uint32_t ssd_f2u(float value) { return std::bit_cast<uint32_t>(value); }
uint32_t rd32(uint32_t addr) { return words.at(addr / 4); }
void wr32(uint32_t addr, uint32_t value) { words.at(addr / 4) = value; }
void wr64(uint32_t addr, uint64_t value) {
    wr32(addr, uint32_t(value));
    wr32(addr + 4, uint32_t(value >> 32));
}
void call_import(GuestContext *ctx, uint32_t stub) {
    assert(stub == 0xfffffff0u && ctx->reserved == capability);
    ++calls;
    ctx->reserved = ssd_f2u(requested);
}
// CAMERA_HELPER
void intro(GuestContext *ctx) {
    // INTRO
}
void arrival(GuestContext *ctx) {
    // ARRIVAL
}
void finish(GuestContext *ctx) {
    // FINISH
}
void apply(GuestContext *ctx) {
    // OVERRIDE
}
int main() {
    for (auto tag : { 0u, capability }) {
        for (auto source : { 1.f, base }) {
            for (float aspect : { 0.f, base, 4.f/3, 16.f/10, 16.f/9, 20.f/9, 3440.f/1440, 32.f/9 }) {
                for (float fov : { 0.4f, 1.f, 1.8f }) {
                    GuestContext ctx{};
                    ctx.reserved = tag;
                    ctx.vfp.d[3] = 0x1122334455667788ULL;
                    calls = 0;
                    requested = aspect;
                    wr32(camera + 0x60, ssd_f2u(fov));
                    wr32(camera + 0x64, ssd_f2u(source));
                    ctx.r[1] = 0x80;
                    ctx.r[4] = camera;
                    intro(&ctx);
                    assert(calls == unsigned(tag == capability && source == base));
                    assert(rd32(0x88) == 0x55667788 && rd32(0x8c) == 0x11223344);
                    const auto projection = rd32(camera + 0x64);
                    ctx.r[5] = camera - 0x10;
                    for (int frame = 0; frame < 3; ++frame) {
                        calls = 0;
                        ctx.r[4] = 1;
                        wr32(camera + 0x60, ssd_f2u(fov));
                        wr32(camera + 0x64, ssd_f2u(source));
                        arrival(&ctx);
                        assert(calls == unsigned(tag == capability && source == base));
                        assert(rd32(camera + 0x64) == projection);
                        finish(&ctx);
                        assert(rd32(camera + 0x64) == ssd_f2u(source));
                    }
                    ctx.r[4] = 0;
                    finish(&ctx);
                    assert(ctx.r[13] == 4 * 0x1e4 && rd32(camera + 0x64) == ssd_f2u(source));
                    calls = 0;
                    wr32(camera + 0x60, ssd_f2u(fov));
                    apply(&ctx);
                    assert(rd32(camera + 0x64) == projection);
                    assert(rd32(0x1f0) == 0x55667788 && rd32(0x1f4) == 0x11223344);
                    assert(ctx.reserved == tag);
                    const bool query = tag == capability && source == base;
                    assert(calls == unsigned(query));
                    const bool expand = query && aspect > 0;
                    assert(rd32(camera + 0x64) == ssd_f2u(expand ? aspect : source));
                    const float result = std::bit_cast<float>(rd32(camera + 0x60));
                    if (expand && aspect < base)
                        assert(std::abs(std::tan(result / 2) * aspect - std::tan(fov / 2) * base) < 1e-5f);
                    else
                        assert(result == fov);
                }
            }
        }
    }
}
"""


def main():
    data = json.loads((ROOT / "overrides/eboot.json").read_text(encoding="utf-8"))
    entry, = (op for op in data["overrides"] if op["address"] == {
        "c92b9c": "81767f4e", "c92b1c": "81767ee6"})
    source = HARNESS.replace("// OVERRIDE", "\n".join(entry["code"]))
    prelude = data["prelude"]
    start = next(i for i, line in enumerate(prelude) if line.startswith("inline void ssd_expand_camera("))
    source = source.replace("// CAMERA_HELPER", "\n".join(prelude[start:prelude.index("}", start) + 1]))
    for key, address in (("INTRO", "8165feea"), ("ARRIVAL", "817621d6"), ("FINISH", "817621de")):
        op, = (op for op in data["overrides"] if address in str(op["address"]))
        source = source.replace("// " + key, "\n".join(op["code"]))
    include = ROOT / "third_party/recomp/recomp/runtime"
    with tempfile.TemporaryDirectory() as work:
        Path(work, "test.cpp").write_text(source, encoding="utf-8")
        exe = Path(work, "test.exe")
        if shutil.which("cl"):
            cmd = ["cl", "/nologo", "/std:c++20", "/EHsc", f"/I{include}", "test.cpp"]
        else:
            cmd = ["c++", "-std=c++20", f"-I{include}", "test.cpp", "-o", str(exe)]
        subprocess.run(cmd, check=True, cwd=work, timeout=120)
        subprocess.run([str(exe)], check=True, cwd=work, timeout=10)
    print("PASS quest camera override, host compatibility and field of view")


if __name__ == "__main__":
    main()
