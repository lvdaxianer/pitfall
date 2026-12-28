import json
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[2]
skill = (root / "SKILL.md").read_text(encoding="utf-8")
refs = sorted((root / "references").glob("*.md"))
required = ["## Symptom", "## Root cause", "## Wrong pattern", "## Correct solution", "## Verification"]
linked = set(re.findall(r"references/[a-z0-9-]+\.md", skill))
bad = [(r.name, s) for r in refs for s in required if s not in r.read_text(encoding="utf-8")]
orphans = [r.name for r in refs if f"references/{r.name}" not in linked]
evals = json.loads((root / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
eval_refs = {m for e in evals for x in e["expectations"] for m in re.findall(r"[a-z0-9-]+\.md", x)}
missing_eval_refs = [f for f in sorted(eval_refs) if not (root / "references" / f).exists()]

print(f"references on disk: {len(refs)}")
print(f"routed in SKILL.md: {sum(f'references/{r.name}' in linked for r in refs)}")
print(f"references missing required sections: {len(bad)}")
print(f"orphan references (not routed): {len(orphans)}")
print(f"eval scenarios: {len(evals)}, referenced ref files missing: {len(missing_eval_refs)}")
