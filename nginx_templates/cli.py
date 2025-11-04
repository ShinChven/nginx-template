import argparse
import datetime as _dt
import os
import sys


TEMPLATE_80 = (
    """
# __DATE__
server {
        listen 80;

        # ========= edit your your domain here =========
        server_name __SERVER_NAME__;

        location / {
                proxy_set_header X-Forwarded-Host $host;
                proxy_set_header X-Real-IP $remote_addr;
                proxy_set_header X-Forwarded-Server $host;
                proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

                # ========= edit your app's host here =========
                proxy_pass __UPSTREAM__;

                proxy_http_version 1.1;
                proxy_set_header Upgrade $http_upgrade;
                proxy_set_header Connection "upgrade";
        }
}
"""
).lstrip("\n")


TEMPLATE_REDIRECT = (
    """
# __DATE__
server {
    server_name __SERVER_NAME__;
    return 301 __UPSTREAM__$request_uri;

    # ... other configs
}
"""
).lstrip("\n")


def _build_content(template_id: str, server_name: str, upstream: str) -> str:
    today = _dt.datetime.now().strftime("%c")
    if template_id == "80":
        tpl = TEMPLATE_80
    elif template_id == "redirect":
        tpl = TEMPLATE_REDIRECT
    else:
        raise ValueError(f"Unsupported template: {template_id}")

    return (
        tpl.replace("__DATE__", today)
        .replace("__SERVER_NAME__", server_name)
        .replace("__UPSTREAM__", upstream)
    )


from typing import Optional, List


def _prompt_if_missing(value: Optional[str], prompt: str) -> str:
    if value:
        return value
    while True:
        entered = input(prompt).strip()
        if entered:
            return entered
        print("Please enter a non-empty value.")


def _ensure_parent_dir(path: str) -> None:
    d = os.path.dirname(os.path.abspath(path))
    if d and not os.path.exists(d):
        os.makedirs(d, exist_ok=True)


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="nginx-template",
        description=(
            "Generate nginx configuration files from predefined templates. "
            "Missing options are prompted interactively."
        ),
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="Output file path for the generated config (appends by default).",
    )
    parser.add_argument(
        "-t",
        "--template",
        choices=["80", "redirect"],
        help="Template ID to use: '80' or 'redirect'.",
    )
    parser.add_argument(
        "--server-name",
        "--domain",
        dest="server_name",
        help="Domain name for 'server_name' (e.g., example.com).",
    )
    parser.add_argument(
        "--upstream",
        help=(
            "Target URL: for '80' used as proxy_pass; for 'redirect' used as base URL (e.g., https://example.com)."
        ),
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite output file instead of appending.",
    )

    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    ns = parse_args(sys.argv[1:] if argv is None else argv)

    file_path = _prompt_if_missing(ns.file, "Output file path: ")
    template_id = _prompt_if_missing(ns.template, "Template ID (80|redirect): ")
    while template_id not in {"80", "redirect"}:
        print("Unsupported template. Choose '80' or 'redirect'.")
        template_id = _prompt_if_missing(None, "Template ID (80|redirect): ")

    server_name = _prompt_if_missing(ns.server_name, "server_name (domain): ")
    upstream = _prompt_if_missing(
        ns.upstream,
        (
            "upstream (proxy_pass target for '80', or base URL for 'redirect'): "
        ),
    )

    try:
        content = _build_content(template_id, server_name, upstream)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    mode = "w" if ns.overwrite else "a"
    try:
        _ensure_parent_dir(file_path)
        with open(file_path, mode, encoding="utf-8") as f:
            if mode == "a":
                # Add a separating newline when appending
                f.write("\n" if os.path.exists(file_path) else "")
            f.write(content)
        action = "Overwrote" if ns.overwrite else "Appended to"
        print(f"{action} {file_path}")
    except OSError as exc:
        print(f"Failed to write file: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
