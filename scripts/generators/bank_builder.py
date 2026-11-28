"""Phase 15 bank builder: emits _data/practice-sets/*.json for scarce units.

For each scarce unit (E07, P12, C07, M08, C06, P09, P10) it runs every matching
generator over seeded RNGs and writes one practice-set JSON file per unit,
following the docs/03 §2.5 schema with sourceType "unlimited-unit".
"""
from __future__ import annotations
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from generators.base import SeededRNG
from generators.registry import REGISTRY

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
OUT_DIR = os.path.join(ROOT, "_data", "practice-sets")
SOL_DIR = os.path.join(ROOT, "_data", "solutions")

UNITS = {
    "E07": ("FEEE", "Analog Circuits (OP-AMP)"),
    "P12": ("PHYS", "Reflection of Light"),
    "C07": ("CHEM", "Water"),
    "M08": ("MATH", "Partial Differentiation"),
    "C06": ("CHEM", "Metallurgy"),
    "P09": ("PHYS", "Thermal Expansion of Solids"),
    "P10": ("PHYS", "Transmission of Heat"),
}

PER_TEMPLATE = 6          # questions per template
SEED_BASE = 9000


def unit_classes(unit_id: str):
    return [(cls, tpl) for (cls, tpl) in REGISTRY
            if cls.unit_id == unit_id]


def build_unit(unit_id: str):
    subject_id, title = UNITS[unit_id]
    entries = unit_classes(unit_id)
    questions, solutions = [], {}
    seq = 0
    seed_offset = SEED_BASE + UNITS_ORDER.index(unit_id) * 100 if unit_id in UNITS_ORDER else 0
    for ci, (cls, tpl) in enumerate(entries):
        for k in range(PER_TEMPLATE):
            seed = seed_offset + ci * 10 + k
            q = None
            for attempt in range(40):
                rng = SeededRNG(seed + attempt)
                try:
                    q = cls().generate(rng)
                    break
                except AssertionError:
                    continue
            if q is None:
                raise RuntimeError(f"could not generate distinct question for {unit_id}/{tpl} #{k}")
            qid = f"{unit_id}-{tpl[:3].upper()}{k + 1:02d}"
            seq += 1
            question = {
                "id": qid,
                "qNumber": seq,
                "sourceType": "unlimited-unit",
                "subjectId": subject_id,
                "unitId": unit_id,
                "category": q["category"],
                "fullTwelfths": 12 if q["category"] == 1 else 24,
                "negativeTwelfths": 3 if q["category"] == 1 else 0,
                "stemLatex": q["stem"],
                "stemFigure": None,
                "options": q["options"],
                "key": {
                    "status": "active",
                    "correct": q["correct_letters"],
                    "keyTier": "sympy-verified-original",
                    "sourceRef": f"procedural:{qid}@{tpl}",
                },
                "difficulty": q["difficulty"],
                "tags": q["tags"],
            }
            questions.append(question)
            solutions[qid] = q["solution"]

    set_id = f"unlimited-{unit_id.lower()}"
    set_doc = {
        "setId": set_id,
        "sourceType": "unlimited-unit",
        "setKind": "unlimited-unit",
        "title": f"Unlimited Unit Practice · {title}",
        "subjectIds": [subject_id],
        "unitIds": [unit_id],
        "questionCount": len(questions),
        "maxTwelfths": 12 * len(questions),
        "recommendedMinutes": len(questions) * 2,
        "authoringNote": f"Procedurally generated, 100% originally authored, SymPy-verified ({len(questions)} questions).",
        "questions": questions,
    }
    return set_doc, solutions


UNITS_ORDER = ["E07", "P12", "C07", "M08", "C06", "P09", "P10"]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    manifest_add = []
    os.makedirs(SOL_DIR, exist_ok=True)
    for unit_id in UNITS_ORDER:
        set_doc, solutions = build_unit(unit_id)
        qid = set_doc["setId"]
        # set JSON (schema §2.5, no embedded solutions)
        path = os.path.join(OUT_DIR, f"{qid}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(set_doc, fh, ensure_ascii=False, indent=2)
        # companion worked solutions (schema §2.3), as data-loader expects
        sol_path = os.path.join(SOL_DIR, f"practice-{qid}.solutions.json")
        with open(sol_path, "w", encoding="utf-8") as fh:
            json.dump({"solutions": solutions}, fh, ensure_ascii=False, indent=2)
        print(f"[built] {path}  ({set_doc['questionCount']} questions) + {os.path.basename(sol_path)}")
        manifest_add.append({"setId": qid, "title": set_doc["title"],
                             "questionCount": set_doc["questionCount"],
                             "dataFile": f"./_data/practice-sets/{qid}.json",
                             "solutionsFile": f"./_data/solutions/practice-{qid}.solutions.json"})
    # update manifest entries (idempotent: drop any prior entry for these setIds)
    manifest_path = os.path.join(ROOT, "_data", "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    new_ids = {e["setId"] for e in manifest_add}
    existing = [e for e in (manifest.get("practiceSets") or []) if e.get("setId") not in new_ids]
    manifest["practiceSets"] = existing + manifest_add
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    print(f"[manifest] updated _data/manifest.json with {len(manifest_add)} unlimited-unit sets")


if __name__ == "__main__":
    main()
