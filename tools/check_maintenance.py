"""Read-only weekly repository report; uses gh and the Python standard library."""

import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path
from urllib.parse import quote

from tools.check_openapi_drift import load_json


def github_json(endpoint, *, paginate=False):
    command = ["gh", "api", endpoint]
    if paginate:
        command.extend(["--paginate", "--slurp"])
    result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=45)
    return json.loads(result.stdout)


def main():
    repository = os.environ.get("GITHUB_REPOSITORY", "wa-pis/api-cloudvps-py")
    revision = os.environ.get("GITHUB_SHA", "master")
    web = f"https://github.com/{repository}"
    api = f"repos/{repository}"
    lines = ["## Еженедельная проверка api-cloudvps-py", ""]
    failed = False
    unavailable = False
    schema_status = os.environ.get("OPENAPI_EXIT_CODE", "")
    if schema_status == "0":
        lines.append("- API: поддерживаемые операции совпадают; известные исключения учтены.")
    elif schema_status == "1":
        failed = True
        lines.append("- API: обнаружен drift. Проверьте добавленные/удалённые операции в compare.")
    else:
        unavailable = True
        lines.append("- API: проверка неполна или схема недоступна. См. диагностику compare.")

    errors = (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError)
    try:
        runs = github_json(
            f"{api}/actions/workflows/ci.yml/runs?branch=master&event=push&per_page=1"
        )
        if not runs["workflow_runs"]:
            raise ValueError("no master CI runs")
        run = runs["workflow_runs"][0]
        if run["status"] != "completed":
            unavailable = True
        elif run["conclusion"] != "success":
            failed = True
        lines.append(f"- Последний CI master: {run['status']} / {run['conclusion'] or 'pending'}.")
        lines.append(f"  {run['html_url']}")
        lines.append("  При сбое изучите журнал CI; новые изменения не сливать автоматически.")
    except errors as error:
        unavailable = True
        lines.append(f"- CI: данные недоступны ({type(error).__name__}); проверьте GitHub/права.")

    try:
        pages = github_json(f"{api}/pulls?state=open&per_page=100", paginate=True)
        if not isinstance(pages, list) or not all(isinstance(page, list) for page in pages):
            raise ValueError("invalid pull request pages")
        updates = [pr for page in pages for pr in page if pr["user"]["login"] == "dependabot[bot]"]
        lines.append(f"- Открытые PR Dependabot: {len(updates)}.")
        for pr in updates:
            lines.append(f"  - {web}/pull/{int(pr['number'])}")
        if updates:
            lines.append("  Проверьте изменения зависимостей и CI перед ручным слиянием.")
    except errors as error:
        unavailable = True
        lines.append(f"- Dependabot: данные недоступны ({type(error).__name__}); проверьте доступ.")

    try:
        project_path = Path(__file__).parents[1] / "pyproject.toml"
        project = tomllib.loads(project_path.read_text())["project"]
        published = load_json("https://pypi.org/pypi/api-cloudvps-py/json")["info"]["version"]
        if not isinstance(published, str) or not published:
            raise ValueError("invalid PyPI version")
        lines.append(f"- PyPI: {published}; проверяемый checkout: {project['version']}.")
        if published != project["version"]:
            lines.append(
                "  Версии различаются: проверьте намерение релиза; публикация не запускается."
            )
        comparison = github_json(
            f"{api}/compare/{quote('v' + published, safe='')}...{quote(revision, safe='')}"
        )
        if comparison["status"] not in {"ahead", "identical"}:
            failed = True
            lines.append(
                "  Checkout не является продолжением опубликованного тега; проверьте историю."
            )
        lines.append(f"  Коммитов после опубликованного тега: {int(comparison['ahead_by'])}.")
        lines.append(f"  {web}/compare/v{quote(published, safe='')}...{quote(revision, safe='')}")
        lines.append("  Наличие коммитов после релиза само по себе не требует нового релиза.")
    except errors as error:
        unavailable = True
        lines.append(
            f"- PyPI/сравнение: данные недоступны ({type(error).__name__}); повторите проверку."
        )

    lines.extend(["", "Проверка только читает данные. Облачных ресурсов, merge и публикаций нет."])
    report = "\n".join(lines)
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as output:
            output.write(report + "\n")
    return 2 if unavailable else int(failed)


if __name__ == "__main__":
    sys.exit(main())
