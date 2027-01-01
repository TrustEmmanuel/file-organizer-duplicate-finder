# ============================================================
# file-organizer-duplicate-finder
# ============================================================
# Step 1: scan a folder and print every file in it.
# Step 2: sort files into folders by type (extension rules).
# Coming later:
#   - Find duplicates by size + content hash
#   - Dry-run mode and safety polish
# ============================================================

import os
import shutil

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


def organize(folder):
    """Move every file into a subfolder named after its category."""
    moved = {}
    for name in list_files(folder):
        category = get_category(name)
        dest_dir = os.path.join(folder, category)
        os.makedirs(dest_dir, exist_ok=True)  # create the folder if missing
        shutil.move(os.path.join(folder, name), os.path.join(dest_dir, name))
        moved[category] = moved.get(category, 0) + 1
    return moved
# ===== END: Step 2 =====


# ===== START: Main program =====
def main():
    if not os.path.isdir(TARGET_FOLDER):
        print(f"Folder not found: {TARGET_FOLDER}")
        return
    moved = organize(TARGET_FOLDER)
    print("Sorted files:")
    for category, count in moved.items():
        print(f"  {category:<12} {count} file(s)")


if __name__ == "__main__":
    main()
# ===== END: Main program =====
