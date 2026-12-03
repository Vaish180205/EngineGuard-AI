from pathlib import Path
import shutil

PROJECT_ROOT = Path(__file__).resolve().parent

print("=" * 55)
print("ENGINEGUARD AI - PROJECT CLEANUP")
print("=" * 55)

# Only explicitly identified temporary files
TEMP_FILES = [
    PROJECT_ROOT / "notebooks" / "tempCodeRunnerFile.py"
]

deleted_files = 0
deleted_folders = 0

# Delete temporary files
for file_path in TEMP_FILES:

    if file_path.exists():
        file_path.unlink()
        deleted_files += 1
        print(f"Deleted temporary file: {file_path.name}")
    else:
        print(f"Already absent: {file_path.name}")


# Remove Python cache folders
for folder in PROJECT_ROOT.rglob("__pycache__"):

    if folder.is_dir():
        shutil.rmtree(folder)
        deleted_folders += 1
        print(f"Removed cache folder: {folder}")


# Remove standalone compiled Python files
for file_path in PROJECT_ROOT.rglob("*.pyc"):

    if file_path.is_file():
        file_path.unlink()
        deleted_files += 1
        print(f"Removed compiled file: {file_path}")


print("\n" + "=" * 55)
print("CLEANUP COMPLETED")
print("=" * 55)

print("Files deleted:", deleted_files)
print("Cache folders deleted:", deleted_folders)

print("\nYour ML scripts, models, datasets and results are preserved.")
