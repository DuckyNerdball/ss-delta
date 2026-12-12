"""Generate experimental quest camera overrides without changing release inputs."""
import json
from pathlib import Path
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "overrides/eboot.json").read_text(encoding="utf-8"))
    data["features"].append("quest_aspect")
    data["prelude"].extend([
        "#ifdef _WIN32",
        'extern "C" { __declspec(dllexport) inline float (*ssd_quest_aspect_v1)() = nullptr; }',
        "#else",
        'extern "C" float (*ssd_quest_aspect_v1)();',
        "#endif",
    ])
    # f_81766b1c refreshes both fields from the source camera at 81766be6/81766bee.
    # Adjust only the final copy, immediately before 81767f52 builds its matrices.
    data["overrides"].append({
        "address": {"c92b9c": "81767f4e", "c92b1c": "81767ee6"},
        "insn": "vstr d3, [sl, #0x1f0]",
        "why": "Expand the quest view without touching the source camera or journal cameras",
        "code": [
            "wr64(ctx->r[10] + 0x1f0u, ctx->vfp.d[3]);",
            "if (ssd_quest_aspect_v1) {",
            "    const auto camera = ctx->r[10] + 0x1e0u;",
            "    const float base = 960.f / 544.f;",
            "    if (rd32(camera + 0x64) == ssd_f2u(base)) {",
            "        const float aspect = ssd_quest_aspect_v1();",
            "        if (aspect > 0.f) {",
            "            if (aspect < base) {",
            "                const auto bits = rd32(camera + 0x60);",
            "                float v;",
            "                std::memcpy(&v, &bits, sizeof(v));",
            "                wr32(camera + 0x60, ssd_f2u(2.f * std::atan(std::tan(v * 0.5f) * base / aspect)));",
            "            }",
            "            wr32(camera + 0x64, ssd_f2u(aspect));",
            "        }",
            "    }",
            "}",
        ],
    })
    json.dump(data, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
