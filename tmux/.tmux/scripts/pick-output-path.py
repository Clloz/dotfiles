import re
import shutil
import subprocess
import sys


# Keep quoted paths intact and recognize escaped spaces in unquoted paths.
COMPONENT = r"(?:[\w.@%+=,~-]|\\[ \t])+"
PATH_TOKEN = re.compile(
    rf"""(?P<url>[a-z][a-z0-9+.-]*://[^\s"'<>]+)
        | "(?P<double>[^"\r\n]+)" | '(?P<single>[^'\r\n]+)'
        | (?<![\w./~-])(?P<bare>(?:[~.]?\.?/|{COMPONENT}/)
            {COMPONENT}(?:/{COMPONENT})*/?)""",
    re.IGNORECASE | re.VERBOSE,
)
URL_SCHEME = re.compile(r"[a-z][a-z0-9+.-]*://", re.IGNORECASE)


def extract_paths(screen):
    for match in PATH_TOKEN.finditer(screen):
        if match["url"]:
            continue
        path = match["double"] or match["single"]
        if path is None:
            path = re.sub(r"\\([ \t])", r"\1", match["bare"].rstrip(".,"))
        if "/" in path and not URL_SCHEME.match(path):
            yield path


def main(socket_path, window_id, client_name):
    tmux = ["tmux", "-S", socket_path]

    def message(text):
        subprocess.run([*tmux, "display-message", "-c", client_name, text])

    if not shutil.which("fzf"):
        message("Path picker: fzf is not installed")
        return

    panes = subprocess.run(
        [*tmux, "list-panes", "-t", window_id, "-F", "#{pane_id}"],
        capture_output=True, text=True,
    )
    if panes.returncode:
        message("Path picker: window is no longer available")
        return

    candidates = set()
    for pane in panes.stdout.splitlines():
        capture = subprocess.run(
            [*tmux, "capture-pane", "-pJ", "-t", pane],
            capture_output=True, encoding="utf-8", errors="replace",
        )
        if capture.returncode == 0:
            candidates.update(extract_paths(capture.stdout))

    if not candidates:
        message("Path picker: no paths found in visible panes")
        return

    selection = subprocess.run(
        ["fzf", "--prompt=path> ", "--layout=reverse", "--no-multi"],
        input="\n".join(sorted(candidates)) + "\n",
        stdout=subprocess.PIPE, encoding="utf-8",
    )
    path = selection.stdout.removesuffix("\n")
    if selection.returncode or path not in candidates:
        return

    copied = subprocess.run(
        [*tmux, "load-buffer", "-w", "-t", client_name, "-"],
        input=path.encode("utf-8"),
    )
    if copied.returncode == 0:
        message("Path copied")


if __name__ == "__main__":
    main(*sys.argv[1:])
