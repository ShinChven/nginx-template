# nginx-templates

Generate nginx configuration files from simple templates via a Python CLI.

## Install / Run

You can run it directly with Python in this repo:

- Python: `python -m nginx_templates.cli`
- Or after installing via `pip`/build, use the console script: `nginx-template`

This project uses `pyproject.toml` for metadata and a console script entry.

## Installation

Install directly from GitHub using pip:

```
pip install git+https://github.com/ShinChven/nginx-template.git
```

After installation, the CLI is available as `nginx-template`.

### Upgrade

To upgrade to the latest version from GitHub:

```
pip install --upgrade --no-cache-dir git+https://github.com/ShinChven/nginx-template.git
```

## Usage

- Append to a file (default):
  `python -m nginx_templates.cli path/to/nginx.conf -t 80 --server-name example.com --upstream http://127.0.0.1:3000`

- Overwrite a file:
  `python -m nginx_templates.cli path/to/nginx.conf -t redirect --server-name old.example.com --upstream https://new.example.com --overwrite`

Any missing options are prompted interactively:

- `file` (output path)
- `template` (`80` or `redirect`)
- `server_name` (domain)
- `upstream` (proxy_pass target for `80`, base URL for `redirect`)

## Templates

- `80`: Reverse proxy on port 80 with common headers and upgrade settings.
- `redirect`: 301 redirect preserving `\$request_uri` to the provided base URL.

## Notes

- By default, content is appended to the target file (mimics `>>`). Use `--overwrite` to replace the file contents.
- Generated files include a timestamp comment at the top.
