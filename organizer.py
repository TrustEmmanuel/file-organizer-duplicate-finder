# ============================================================
# file-organizer-duplicate-finder
# ============================================================
# Step 1: scan a folder and print every file in it.
# Step 2: sort files into folders by type (extension rules).
# Step 3: find duplicates by size filter + content hash.
# Step 4: dry-run mode, name-clash safety, wasted-space report.
# Coming later:
#   - README (what it does, how to run it, 2 things learned)
# ============================================================

import hashlib
import os
import shutil
import sys

TARGET_FOLDER = "sample_files"  # the messy folder we are cleaning

# Which extension belongs in which category folder
CATEGORY_RULES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp"],
    "PDFs": [".pdf"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov"],
    "Audio": [".mp3", ".wav", ".m4a"],
    "Documents": [".txt", ".doc", ".docx", ".xls", ".xlsx"],
}


# ===== START: Step 1 - Walk the folder and list files =====
def list_files(folder):
    """Return a list of every file (not folder) inside 'folder'."""
    found = []
    for name in os.listdir(folder):
        full_path = os.path.join(folder, name)
        if os.path.isfile(full_path):  # skip subfolders for now
            found.append(name)
    return found
# ===== END: Step 1 =====


# ===== START: Step 2 - Sort files into folders by type =====
def get_category(filename):
    """Return the category folder a file belongs to, based on its extension."""
    extension = os.path.splitext(filename)[1].lower()  # ".JPG" -> ".jpg"
    for category, extensions in CATEGORY_RULES.items():
        if extension in extensions:
            return category
    return "Other"


def organize(folder, dry_run=False):
    """Move every file into a subfolder named after its category."""
    moved = {}
    for name in list_files(folder):
        category = get_category(name)
        if dry_run:
            print(f"  Would move: {name} -> {category}/")
            moved[category] = moved.get(category, 0) + 1
            continue  # Step 4: dry run never touches the disk
        dest_dir = os.path.join(folder, category)
        os.makedirs(dest_dir, exist_ok=True)  # create the folder if missing
        dest_path = unique_dest(dest_dir, name)
        shutil.move(os.path.join(folder, name), dest_path)
        moved[category] = moved.get(category, 0) + 1
    return moved
# ===== END: Step 2 =====


# ===== START: Step 3 - Find duplicates (size filter + hash) =====
def walk_files(folder):
    """Return every file path inside 'folder', including subfolders."""
    paths = []
    for root, dirs, files in os.walk(folder):
        for name in files:
            paths.append(os.path.join(root, name))
    return paths


def hash_file(path):
    """Return a fingerprint of the file's content (sha256, as hex text)."""
    h = hashlib.sha256()
    with open(path, "rb") as file:  # "rb" = read bytes, works for any file type
        while chunk := file.read(65536):  # 64 KB at a time, so big files stay cheap
            h.update(chunk)
    return h.hexdigest()


def find_duplicates(folder):
    """Group files by size, then prove same-size files with a content hash."""
    by_size = {}
    for path in walk_files(folder):
        size = os.path.getsize(path)
        by_size.setdefault(size, []).append(path)

    duplicates = {}  # content hash -> list of paths that share it
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue  # unique size = definitely unique file, skip hashing
        by_hash = {}
        for path in paths:
            digest = hash_file(path)
            by_hash.setdefault(digest, []).append(path)
        for digest, group in by_hash.items():
            if len(group) > 1:
                duplicates[digest] = group
    return duplicates
# ===== END: Step 3 =====


# ===== START: Step 4 - Safety helpers =====
def unique_dest(dest_dir, name):
    """If the name is taken in dest_dir, try (2), (3)... before the extension."""
    base, extension = os.path.splitext(name)
    candidate = os.path.join(dest_dir, name)
    counter = 2
    while os.path.exists(candidate):  # Step 4: never overwrite an existing file
        candidate = os.path.join(dest_dir, f"{base} ({counter}){extension}")
        counter += 1
    return candidate
# ===== END: Step 4 =====


# ===== START: Main program =====
def main():
    dry_run = "--dry-run" in sys.argv  # Step 4: py organizer.py --dry-run
    if not os.path.isdir(TARGET_FOLDER):
        print(f"Folder not found: {TARGET_FOLDER}")
        return
    note = " (DRY RUN - nothing will be moved)" if dry_run else ""
    print(f"Scanning {TARGET_FOLDER}{note}")

    moved = organize(TARGET_FOLDER, dry_run=dry_run)
    print("Sorted files:")
    for category, count in moved.items():
        print(f"  {category:<12} {count} file(s)")

    duplicates = find_duplicates(TARGET_FOLDER)
    if not duplicates:
        print("No duplicates found.")
        return
    wasted = 0
    print(f"Found {len(duplicates)} duplicate group(s):")
    for digest, group in duplicates.items():
        print(f"  Same content (hash {digest[:8]}...):")
        for path in group:
            print(f"    - {path}")
        wasted += sum(os.path.getsize(p) for p in group[1:])
    print(f"Keeping one copy of each group would free {wasted} bytes.")


if __name__ == "__main__":
    main()
# ===== END: Main program =====
