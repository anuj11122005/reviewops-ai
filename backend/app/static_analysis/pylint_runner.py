"""Pylint runner for Python code analysis."""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any

from app.static_analysis.base import StaticAnalysisRunner

logger = logging.getLogger(__name__)


class PylintRunner(StaticAnalysisRunner):
    """Runs Pylint on Python files."""

    async def run(self, files: list[dict[str, Any]]) -> dict[str, Any]:
        """Run pylint using stdin to correctly resolve imports from the current workspace."""
        python_files = [f for f in files if f["filename"].endswith(".py")]
        if not python_files:
            return {"tool": "pylint", "status": "skipped", "issues": []}

        try:
            issues = []

            async def run_pylint_on_file(f: dict[str, Any]) -> None:
                cmd = [
                    sys.executable,
                    "-m",
                    "pylint",
                    "--from-stdin",
                    f["filename"],
                    "--output-format=json",
                    "--exit-zero",
                ]
                # Run pylint in the backend directory so it can resolve local modules (e.g. app.*)
                # Static analysis runners are executed from within the backend process context
                cwd = Path.cwd()
                if cwd.name != "backend" and (cwd / "backend").exists():
                    cwd = cwd / "backend"

                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=str(cwd),
                )

                stdout, stderr = await process.communicate(
                    input=f["content"].encode("utf-8")
                )

                if stdout.strip():
                    try:
                        file_issues = json.loads(stdout.decode())
                        for issue in file_issues:
                            # Path is already exactly f["filename"] because of --from-stdin
                            issue["path"] = issue.get("path", f["filename"]).replace(
                                "\\", "/"
                            )
                        issues.extend(file_issues)
                    except json.JSONDecodeError:
                        logger.warning(
                            f"[PylintRunner] Invalid JSON output from Pylint for {f['filename']}: {stdout.decode()}"
                        )

            # Run concurrently for all python files
            await asyncio.gather(*(run_pylint_on_file(f) for f in python_files))

            return {"tool": "pylint", "status": "success", "issues": issues}

        except Exception as e:
            logger.exception(f"[PylintRunner] Crashed during execution: {e}")
            return {"tool": "pylint", "status": "error", "error": str(e)}
