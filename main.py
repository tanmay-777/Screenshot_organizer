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
    parent_destination_folder = Path(parent_destination_folder)
    source_folder = Path(source_folder)
    ss_move_count = 0
    video_move_count = 0
    logs = []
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
                logs.append(f"[DRY RUN]: {item.name} ----> {clean_name}/{media_folder}/{destination_file.name}")
                if media_folder == "Clips":
                    video_move_count += 1
                else:
                    ss_move_count += 1        
            else:
                try:
                    game_destination_folder.mkdir(parents=True, exist_ok=True)
                    shutil.move(item,destination_file)
                    logs.append(f"[MOVED] {item.name} ----> {clean_name}/{media_folder}/{destination_file.name}")
                    if media_folder == "Clips":
                        video_move_count += 1
                    else:
                        ss_move_count += 1
                except PermissionError:
                    logs.append(f"[BUSY] {item.name} is still saving, will retry")

    return ss_move_count,video_move_count,logs

if __name__ == "__main__":
    folder = Path(r"D:\Programming Projects\Github_files\test_captures")
    parent_destination_folder = Path(r"D:\Programming Projects\Github_files\test_organised_folder")
    DRY_RUN = True
    ss_move_count,video_move_count,logs = organize_captures(folder,parent_destination_folder, DRY_RUN)

    for line in logs:
        print(line)

    if ss_move_count == 0 and video_move_count == 0:
        print("Folder Is Already Clean, Nothing To Move")
    else:
        if ss_move_count:
            print(f"Sorted {ss_move_count} Screenshots")
        if video_move_count:
            print(f"Sorted {video_move_count} Video Clips")