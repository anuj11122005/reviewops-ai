"""ESLint runner for JavaScript/TypeScript code analysis."""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any

from app.static_analysis.base import StaticAnalysisRunner

logger = logging.getLogger(__name__)


class ESLintRunner(StaticAnalysisRunner):
    """Runs ESLint on JS/TS files."""

    async def run(self, files: list[dict[str, Any]]) -> dict[str, Any]:
        """Run eslint using stdin to correctly resolve configuration from the workspace."""
        js_ts_files = [
            f for f in files if f["filename"].endswith((".js", ".jsx", ".ts", ".tsx"))
        ]
        if not js_ts_files:
            return {"tool": "eslint", "status": "skipped", "issues": []}

        try:  # pylint: disable=broad-exception-caught
            issues = []

            async def run_eslint_on_file(f: dict[str, Any]) -> None:
                npx_cmd = "npx.cmd" if sys.platform == "win32" else "npx"

                # ESLint must be run from the frontend directory to find package.json and .eslintrc
                cwd = Path.cwd()
                if cwd.name != "frontend" and cwd.name != "backend":
                    if (cwd / "frontend").exists():
                        cwd = cwd / "frontend"
                elif cwd.name == "backend" and (cwd.parent / "frontend").exists():
                    cwd = cwd.parent / "frontend"

                try:
                    rel_filename = (
                        Path(f["filename"]).relative_to("frontend").as_posix()
                    )
                except ValueError:
                    rel_filename = f["filename"]

                cmd = [
                    npx_cmd,
                    "--yes",
                    "eslint",
                    "--stdin",
                    "--stdin-filename",
                    rel_filename,
                    "--format",
                    "json",
                ]

                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    cwd=str(cwd),
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )

                stdout, _ = await process.communicate(
                    input=f["content"].encode("utf-8")
                )

                if stdout.strip():
                    try:
                        file_issues = json.loads(stdout.decode())
                        for issue in file_issues:
                            # Restore original path
                            for msg in issue.get("messages", []):
                                issues.append(
                                    {
                                        "path": f["filename"].replace("\\", "/"),
                                        "line": msg.get("line"),
                                        "ruleId": msg.get("ruleId"),
                                        "message": msg.get("message"),
                                        "severity": msg.get("severity"),
                                    }
                                )
                    except json.JSONDecodeError:
                        logger.warning(
                            f"[ESLintRunner] Invalid JSON output from ESLint for {f['filename']}: {stdout.decode()}"
                        )
                elif process.returncode not in (0, 1):
                    # Only log if it failed and produced no JSON output
                    logger.warning(
                        f"[ESLintRunner] Failed for {f['filename']} with code {process.returncode}."
                    )

            # Run concurrently for all JS/TS files
            await asyncio.gather(*(run_eslint_on_file(f) for f in js_ts_files))

            if not issues and any(not f["content"] for f in js_ts_files):
                pass  # just in case

            return {"tool": "eslint", "status": "success", "issues": issues}

        except Exception as e:
            logger.exception(f"[ESLintRunner] Crashed during execution: {e}")
            return {"tool": "eslint", "status": "error", "error": str(e)}
