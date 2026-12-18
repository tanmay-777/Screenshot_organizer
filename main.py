from pathlib import Path
import re
import shutil
import time

def extract_game_name(file_stem):
    full_game_name = file_stem.split()

    name_parts = ""
    for words in full_game_name:
        if re.fullmatch(r"\d{2}-\d{2}-\d{4}|\d{4}-\d{2}-\d{2}",words):
            break
        name_parts = (f"{name_parts} {words}")
    clean_name = name_parts.strip()
    if not clean_name:
        clean_name = "Unorganised"
    return clean_name
    

def organize_captures(source_folder,parent_destination_folder,dry_run=True):
    moved_count = 0
    for item in source_folder.iterdir():
        if item.is_file() and item.suffix.lower() in (".png", ".jxr", ".mp4"):
            if item.suffix.lower() == ".mp4":
                media_folder = "Clips"
            else:
                media_folder = "Screenshots"
            clean_name = extract_game_name(item.stem)
            game_destination_folder = parent_destination_folder / clean_name / media_folder
            destination_file = game_destination_folder / item.name
            duplicate_counter = 1
            base_stem = ""
            match = re.search(r"\d{2}[_-]\d{2}[_-]\d{2}_(\d+)$",item.stem)
            if match:
                base_stem = item.stem[:match.start(1)-1]
                duplicate_counter = int(match.group(1))  
            else:
                base_stem = item.stem

            while destination_file.exists():
                
                destination_file = game_destination_folder / f"{base_stem}_{duplicate_counter}{item.suffix}"
                duplicate_counter += 1

            if dry_run:
                print(f"[DRY RUN]: {item.name} ----> {clean_name}/{media_folder}/{destination_file.name}")
                moved_count += 1            
            else:
                try:
                    game_destination_folder.mkdir(parents=True, exist_ok=True)
                    shutil.move(item,destination_file)
                    print(f"[MOVED] {item.name} ----> {clean_name}/{destination_file.name}")
                    moved_count += 1
                except PermissionError:
                    print(f"[BUSY] {item.name} is still saving, will retry")

    if moved_count == 0:
        print("Folder is Already Clean, Nothing To Move")
    else:
        print(f"Sorted {moved_count} Screenshots")

if __name__ == "__main__":
    folder = Path(r"D:\Programming Projects\Github_files\test_captures")
    parent_destination_folder = Path(r"D:\Programming Projects\Github_files\test_organised_folder")
    DRY_RUN = False
    organize_captures(folder,parent_destination_folder, DRY_RUN)