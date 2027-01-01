# ============================================================
# file-organizer-duplicate-finder
# ============================================================
# Step 1: scan a folder and print every file in it.
# Coming later:
#   - Sort files into folders by type
#   - Find duplicates by size + content hash
#   - Dry-run mode and safety polish
# ============================================================

import os

TARGET_FOLDER = "sample_files"  # the messy folder we are cleaning


# ===== START: Step 1 - Walk the folder and list files =====
def list_files(folder):
    """Return a list of every file (not folder) inside 'folder'."""
    found = []
    for name in os.listdir(folder):
        full_path = os.path.join(folder, name)
        if os.path.isfile(full_path):  # skip subfolders for now
            found.append(name)
    return found


def main():
    if not os.path.isdir(TARGET_FOLDER):
        print(f"Folder not found: {TARGET_FOLDER}")
        return
    files = list_files(TARGET_FOLDER)
    print(f"Found {len(files)} file(s) in {TARGET_FOLDER}:")
    for name in files:
        size = os.path.getsize(os.path.join(TARGET_FOLDER, name))
        print(f"  {name}  ({size} bytes)")


if __name__ == "__main__":
    main()
# ===== END: Step 1 =====
