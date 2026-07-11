import argparse
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = [
    "README.md",
    "Dockerfile",
    "docker-compose.yml",
    "prototype/index.html",
    "dify/crosscare_workflow.yml",
    "data/processed/orders_sample.json",
    "data/processed/evaluation_1000.jsonl",
    "outputs/CrossCare_AI_PM_Portfolio.pptx",
    "outputs/CrossCare_JD_Analysis.xlsx",
    "docs/17_data_provenance.md",
    "docs/18_reaudit_report.md",
]
PLACEHOLDERS = {"", "change-me", "demo-crosscare-key", "localhost"}


def read_env(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def command_ok(command: str) -> bool:
    return shutil.which(command) is not None


def github_authenticated() -> bool:
    if not command_ok("gh"):
        return False
    return subprocess.run(["gh", "auth", "status"], capture_output=True, check=False).returncode == 0


def count_jsonl(path: Path) -> int:
    return sum(1 for line in path.open(encoding="utf-8") if line.strip())


def main() -> int:
    parser = argparse.ArgumentParser(description="CrossCare release readiness check")
    parser.add_argument("--profile", choices=["local", "cloud", "github"], default="local")
    parser.add_argument("--env-file", default=".env")
    arguments = parser.parse_args()

    checks: list[dict[str, object]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": passed, "detail": detail})

    add("python", sys.version_info >= (3, 11), f"{sys.version_info.major}.{sys.version_info.minor}")
    missing_files = [item for item in REQUIRED_FILES if not (ROOT / item).is_file()]
    add("required_files", not missing_files, "complete" if not missing_files else ", ".join(missing_files))

    evaluation_path = ROOT / "data/processed/evaluation_1000.jsonl"
    evaluation_count = count_jsonl(evaluation_path) if evaluation_path.exists() else 0
    add("evaluation_set", evaluation_count == 1000, f"{evaluation_count} cases")
    if evaluation_path.exists():
        suites = Counter(
            json.loads(line)["suite"]
            for line in evaluation_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
        expected_suites = {"intent": 600, "order_task": 200, "bilingual_noise": 100, "security": 100}
        add("evaluation_suites", dict(suites) == expected_suites, json.dumps(dict(suites), ensure_ascii=False))

    replay_paths = [ROOT / f"outputs/replay_{mode}.json" for mode in ["baseline", "rag", "agent"]]
    replay_contract_ok = all(
        path.exists() and json.loads(path.read_text(encoding="utf-8")).get("label_contract_version") == 2
        for path in replay_paths
    )
    add("replay_contract", replay_contract_ok, "v2" if replay_contract_ok else "missing or stale")

    dify_text = (ROOT / "dify/crosscare_workflow.yml").read_text(encoding="utf-8")
    add("dify_secret_placeholder", "value: demo-crosscare-key" not in dify_text, "no committed demo secret value")

    if arguments.profile == "cloud":
        env = read_env(ROOT / arguments.env_file)
        add("docker", command_ok("docker"), "installed" if command_ok("docker") else "missing")
        for name in ["POSTGRES_PASSWORD", "CROSSCARE_API_KEY", "DOMAIN"]:
            value = env.get(name, "")
            add(f"env:{name}", value not in PLACEHOLDERS, "configured" if value not in PLACEHOLDERS else "missing or placeholder")

    if arguments.profile == "github":
        add("git_repository", (ROOT / ".git").exists(), "initialized" if (ROOT / ".git").exists() else "not initialized")
        add("github_cli", command_ok("gh"), "installed" if command_ok("gh") else "missing")
        authenticated = github_authenticated()
        add("github_auth", authenticated, "authenticated" if authenticated else "not authenticated")

    passed = all(bool(check["passed"]) for check in checks)
    print(json.dumps({"profile": arguments.profile, "ready": passed, "checks": checks}, ensure_ascii=False, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
