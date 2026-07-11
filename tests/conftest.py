import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_crosscare.db"
os.environ["CROSSCARE_API_KEY"] = "test-key"


def pytest_sessionfinish(session, exitstatus):
    Path("test_crosscare.db").unlink(missing_ok=True)

