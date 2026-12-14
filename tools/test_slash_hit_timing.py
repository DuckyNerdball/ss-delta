"""Exercise the ControlSlash overrides with a C++20 compiler and no game dump."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
HARNESS = r"""
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstring>
#include "aot_abi.h"

using armrecomp::GuestContext;
std::array<uint8_t, 0x100> memory;
uint8_t rd8(uint32_t addr) { return memory.at(addr); }
void wr8(uint32_t addr, uint8_t value) { memory.at(addr) = value; }
uint16_t rd16(uint32_t addr) { return rd8(addr) | (rd8(addr + 1) << 8); }
void wr16(uint32_t addr, uint16_t value) {
    wr8(addr, uint8_t(value));
    wr8(addr + 1, uint8_t(value >> 8));
}
// SCALE
void construct(GuestContext *ctx, uint32_t ctrl) {
    ctx->r[7] = ctrl;
    ctx->r[4] = 0;
    // INIT
}
bool refresh(GuestContext *ctx, uint32_t ctrl, float frame, float dt) {
    ctx->r[6] = ctrl;
    ctx->vfp.f[17] = frame;
    ctx->vfp.f[0] = dt;
    // UPDATE
    return ctx->r[0] == 0; // cbnz at 81502d10 skips ID allocation
}
int main() {
    GuestContext game{};
    memory.fill(0xab);
    for (int fps : {30, 40, 45, 60, 90, 120, 144, 240}) {
        construct(&game, 0);
        construct(&game, 0x80);
        wr8(0xfc, 1); // Chthonian uses a single ID for the entire swing.
        int ids = 0;
        for (int i = 0; i < fps; ++i) {
            const float frame = i * 30.f / fps;
            const bool fresh = refresh(&game, 0, frame, 1.f / fps);
            assert(!refresh(&game, 0x80, frame, 1.f / fps));
            // The first contact can use an ID allocated before the window.
            if (frame + 30.f / fps > 5.f && frame <= 6.f && (!ids || fresh)) ++ids;
        }
        assert(ids == 2);
    }
    for (uint32_t ctrl : {0u, 0x80u}) {
        construct(&game, ctrl);
        assert(refresh(&game, ctrl, 4.999f, 0.0083f));
        assert(refresh(&game, ctrl, 5.251f, 0.0084f));
        assert(!refresh(&game, ctrl, 5.500f, 0.0083f));
        assert(!refresh(&game, ctrl, 5.749f, 0.0083f));
        assert(!refresh(&game, ctrl, 5.999f, 0.0083f));
        assert(refresh(&game, ctrl, 5.999f, 1.f / 30));
        // A held combo at 60 fps reached the hit window before frame 4.5.
        assert(refresh(&game, ctrl, 4.486f, 0.0179f));
        assert(refresh(&game, ctrl, 5.023f, 0.0171f));
        assert(!refresh(&game, ctrl, 5.534f, 0.0166f));
        assert(refresh(&game, ctrl, 0.25f, 0.0083f)); // combo restart
        construct(&game, ctrl);
        assert(refresh(&game, ctrl, 0.25f, 0.0083f)); // recycled allocation
        assert(rd8(ctrl + 0x7d) == 0xab);
    }
}
"""


def main():
    data = json.loads((ROOT / "overrides/eboot.json").read_text(encoding="utf-8"))
    prelude = data["prelude"]
    start = next(i for i, line in enumerate(prelude) if line.startswith("inline float ssd_k30("))
    source = HARNESS.replace("// SCALE", "\n".join(prelude[start:prelude.index("}", start) + 1]))
    for key, address in (("INIT", "815029a0"), ("UPDATE", "81502d06")):
        op, = (op for op in data["overrides"] if op["address"] == address)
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
    print("PASS slash hit timing, single-hit mode, combos and controller reuse")


if __name__ == "__main__":
    main()
