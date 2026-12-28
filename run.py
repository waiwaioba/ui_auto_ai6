from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from common.paths import ALLURE_REPORT_DIR, ALLURE_RESULTS_DIR, ROOT_DIR
from common.settings import ConfigurationError, Settings


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python run.py",
        description=(
            "运行 Web UI 用例；默认有头 Chromium，并自动生成 Allure HTML 报告。"
            "HTML 报告需要由本地 HTTP 服务查看，可用 --serve 自动启动。"
        ),
        epilog=(
            "其余参数交给 Pytest。可以用 -- 分隔，例如："
            "python run.py --base-url https://www.saucedemo.com -- -m order"
        ),
    )
    parser.add_argument(
        "--base-url",
        metavar="URL",
        help="覆盖 UI_BASE_URL，用于本次执行",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="无头运行（仅用于明确不需要观察界面的环境，默认有头）",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="测试完成后启动仅本机可访问的 Allure HTTP 服务并打开报告；按 Ctrl+C 结束",
    )
    parser.add_argument(
        "--port",
        type=int,
        metavar="PORT",
        help="与 --serve 配合的本地端口；不指定时由 Allure 选择空闲端口",
    )
    return parser


def _parse_arguments(argv: list[str]) -> tuple[argparse.Namespace, list[str]]:
    parser = _build_parser()
    if "--" in argv:
        separator = argv.index("--")
        runner_args, pytest_args = argv[:separator], argv[separator + 1 :]
    else:
        runner_args, pytest_args = argv, []
    options, unknown = parser.parse_known_args(runner_args)
    return options, [*unknown, *pytest_args]


def _allure_shell_command(executable: str, arguments: list[str]) -> list[str]:
    command = [executable, *arguments]
    if os.name == "nt" and Path(executable).suffix.lower() in {".bat", ".cmd"}:
        return [os.environ.get("COMSPEC", "cmd.exe"), "/c", *command]
    return command


def _allure_command(executable: str) -> list[str]:
    return _allure_shell_command(
        executable,
        [
            "generate",
            str(ALLURE_RESULTS_DIR),
            "-o",
            str(ALLURE_REPORT_DIR),
            "--clean",
        ],
    )


def _remove_previous_report() -> None:
    if ALLURE_REPORT_DIR.is_dir():
        shutil.rmtree(ALLURE_REPORT_DIR)


def _generate_allure_report(test_exit_code: int) -> int:
    has_results = any(ALLURE_RESULTS_DIR.glob("*-result.json"))
    if not has_results:
        print("未发现 Allure 原始结果，跳过 HTML 报告生成。", file=sys.stderr)
        return test_exit_code

    executable = shutil.which("allure")
    if not executable:
        print(
            "未检测到 Allure CLI，原始结果已保存在 "
            f"{ALLURE_RESULTS_DIR}。\n"
            "安装 Allure CLI（需要 Java）后可手动生成：\n"
            f'  allure generate "{ALLURE_RESULTS_DIR}" '
            f'-o "{ALLURE_REPORT_DIR}" --clean',
            file=sys.stderr,
        )
        return test_exit_code

    completed = subprocess.run(
        _allure_command(executable),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode != 0:
        print("Allure HTML 报告生成失败。", file=sys.stderr)
        output = (completed.stdout or completed.stderr or "").strip()
        if output:
            print(output[-4000:], file=sys.stderr)
        return test_exit_code if test_exit_code != 0 else 1

    print(f"Allure 报告目录：{ALLURE_REPORT_DIR}")
    print("请通过本地 HTTP 服务查看，不要直接双击 index.html（file:// 会被浏览器拦截）：")
    print(f'  allure open "{ALLURE_REPORT_DIR}"')
    print("也可以在下次运行时加 --serve，测试完成后自动启动报告服务。")
    return test_exit_code


def _serve_allure_report(port: int | None) -> int:
    executable = shutil.which("allure")
    if not executable:
        print("未检测到 Allure CLI，无法启动本地报告服务。", file=sys.stderr)
        return 1

    arguments = ["open", "--host", "127.0.0.1"]
    if port is not None:
        arguments.extend(["--port", str(port)])
    arguments.append(str(ALLURE_REPORT_DIR))

    print("正在启动 Allure 本地报告服务，按 Ctrl+C 结束。")
    try:
        completed = subprocess.run(
            _allure_shell_command(executable, arguments),
            check=False,
        )
    except KeyboardInterrupt:
        print("\nAllure 本地报告服务已停止。")
        return 0
    except OSError as exc:
        print(f"无法启动 Allure 本地报告服务：{exc}", file=sys.stderr)
        return 1
    if completed.returncode != 0:
        print("Allure 本地报告服务异常退出。", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    options, pytest_args = _parse_arguments(list(sys.argv[1:] if argv is None else argv))

    if options.port is not None and not options.serve:
        print("--port 只能与 --serve 一起使用。", file=sys.stderr)
        return 2
    if options.port is not None and not 1 <= options.port <= 65535:
        print("--port 必须在 1 到 65535 之间。", file=sys.stderr)
        return 2

    if options.base_url is not None:
        os.environ["UI_BASE_URL"] = options.base_url.strip()
    if options.headless:
        os.environ["UI_HEADLESS"] = "true"

    # The runner always executes from the project root, so relative paths in
    # pytest.ini, test data and report options are stable.
    os.chdir(ROOT_DIR)

    try:
        Settings.from_env()
    except ConfigurationError as exc:
        print(f"配置错误：{exc}", file=sys.stderr)
        return 2

    try:
        _remove_previous_report()
    except OSError as exc:
        print(f"无法清理上一轮 HTML 报告：{exc}", file=sys.stderr)
        return 2

    exit_code = int(pytest.main(pytest_args))
    if exit_code == int(pytest.ExitCode.NO_TESTS_COLLECTED):
        print(
            "没有收集到测试用例。请先在 testcases 下按业务模块添加用例，"
            "再运行 python run.py。",
            file=sys.stderr,
        )
        return exit_code

    exit_code = _generate_allure_report(exit_code)
    if not options.serve:
        return exit_code

    if not (ALLURE_REPORT_DIR / "index.html").is_file():
        print("未找到可查看的 Allure HTML 报告。", file=sys.stderr)
        return exit_code if exit_code != 0 else 1

    serve_code = _serve_allure_report(options.port)
    if serve_code != 0 and exit_code == 0:
        return 1
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
