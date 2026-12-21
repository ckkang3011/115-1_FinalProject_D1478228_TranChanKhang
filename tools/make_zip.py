"""Make the hand-in zip: 115-1_FinalProject_D1478228_TranChanKhang.zip

Run from the project folder:  uv run tools/make_zip.py
The zip is written NEXT TO the project folder (not inside it).
It never contains passwords: real config files, .venv and caches are skipped.
"""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIP_NAME = "115-1_FinalProject_D1478228_TranChanKhang.zip"
SKIP_DIRS = {".git", ".venv", "__pycache__", "_edge_profile"}
SKIP_FILES = {"pc_config.py", "wifi_config.py", "_slides.html"}
REQUIRED = [
    "README.md", "slides/final_project.pdf", "slides/final_project.md", "video/demo.mp4",
    "src/main.py", "pyproject.toml", "uv.lock", "esp32/main.py", "esp32/wifi_config.example.py",
    "node-red/flow.json", "docs/exploded_view.png", "docs/architecture.png", "docs/topics.md",
]


def should_skip(name, is_dir):
    """Return True when a file or folder must not go into the zip."""
    if is_dir:
        return name in SKIP_DIRS
    return name in SKIP_FILES or name.endswith(".pyc")


def collect_files():
    """Return a list of (full_path, path_inside_zip) for every file to include."""
    found = []
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if not should_skip(d, True)]
        for name in files:
            if should_skip(name, False):
                continue
            full = os.path.join(folder, name)
            relative = os.path.relpath(full, ROOT).replace("\\", "/")
            found.append((full, relative))
    return found


def main():
    """Check the required files, then write the zip."""
    files = collect_files()
    inside = {relative for _, relative in files}
    missing = [item for item in REQUIRED if item not in inside]
    for item in missing:
        print("MISSING:", item)
    top = os.path.splitext(ZIP_NAME)[0]
    zip_path = os.path.join(os.path.dirname(ROOT), ZIP_NAME)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for full, relative in files:
            archive.write(full, top + "/" + relative)
    print("files in zip:", len(files), "| missing required:", len(missing))
    print("zip written:", ZIP_NAME)
    if missing:
        print("The zip is NOT ready to hand in until the missing files exist.")


if __name__ == "__main__":
    main()
