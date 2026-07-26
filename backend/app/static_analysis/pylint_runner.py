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

        try:  # pylint: disable=broad-exception-caught
            issues = []

            async def run_pylint_on_file(f: dict[str, Any]) -> None:
                # Run pylint in the backend directory so it can resolve local modules (e.g. app.*)
                cwd = Path.cwd()
                if cwd.name != "backend" and (cwd / "backend").exists():
                    cwd = cwd / "backend"

                try:
                    # Strip 'backend/' so Pylint sees 'app/static_analysis/...' and resolves packages correctly
                    rel_filename = Path(f["filename"]).relative_to("backend").as_posix()
                except ValueError:
                    rel_filename = f["filename"]

                cmd = [
                    sys.executable,
                    "-m",
                    "pylint",
                    "--from-stdin",
                    rel_filename,
                    "--output-format=json",
                    "--exit-zero",
                ]

                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=str(cwd),
                )

                stdout, _ = await process.communicate(
                    input=f["content"].encode("utf-8")
                )

                if stdout.strip():
                    try:
                        file_issues = json.loads(stdout.decode())
                        for issue in file_issues:
                            # Restore original path so the orchestrator maps it correctly
                            issue["path"] = f["filename"].replace("\\", "/")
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
