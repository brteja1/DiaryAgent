"""Check frozen task inputs before running finite or production observations."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[1]


def verify():
    snapshot = json.loads((TASK / "snapshot.json").read_text())
    for name, item in snapshot.items():
        data = (ROOT / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == item["sha256"], name
    return snapshot


snapshot = verify()
mode = sys.argv[1]
if mode == "bounded":
    with tempfile.TemporaryDirectory(prefix="diary-ledger-") as directory:
        subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "scripts/specification/check_consistency.py"), "--output", str(Path(directory) / "finite.json")], cwd=ROOT, check=True)
elif mode == "test":
    subprocess.run([str(ROOT / ".venv/bin/python"), "-m", "pytest", "-q", "tests/test_diary_agent.py", "tests/test_contracts.py", "tests/test_recovery.py"], cwd=ROOT, check=True)
elif mode == "review":
    review = (TASK / "review.md").read_text()
    assert "implementing agent" in review and "Withdrawn" in review and "Limits" in review
    assert not (ROOT / "diary_agent_app/llm.py").exists()
    assert "ollama" not in (ROOT / "requirements.txt").read_text().lower()
    for file in (ROOT / "diary_agent_app").glob("*.py"):
        assert "ollama" not in file.read_text().lower(), file
    for file in ["docs/Specification.md", "docs/Requirements.md", "docs/specification/MathematicalModel.md", "docs/specification/ConsistencyReview.md"]:
        assert file in snapshot
    subprocess.run([sys.executable, str(ROOT / "scripts/install.py"), "--check"], cwd=ROOT, check=True)
    print("Recorded implementing-agent review and installation check; no independent certification.")
else:
    raise SystemExit("Unknown check")
