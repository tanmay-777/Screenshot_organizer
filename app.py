import customtkinter as ctk
from tkinter import filedialog, messagebox
from main import organize_captures
from pathlib import Path

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
app = ctk.CTk()
app.title("Capture Organizer")
app.geometry("560x420")
app.resizable(False, False)

title_label = ctk.CTkLabel(
    app, text="Capture Organizer", font=ctk.CTkFont(size=24, weight="bold")
)
title_label.pack(pady=(24, 2))

subtitle = ctk.CTkLabel(
    app,
    text="Sort game screenshots & video clips into dedicated folders",
    text_color="#9a9a9a",
    font=ctk.CTkFont(size=12),
)
subtitle.pack(pady=(0, 18))




source_path = ctk.StringVar(value="No folder selected")
dest_path = ctk.StringVar(value="No folder selected")
dry_run_var = ctk.BooleanVar(value=True)


def pick_source():
    folder = filedialog.askdirectory(title="Select Captures Folder")
    if folder:
        source_path.set(folder)

def pick_dest():
    folder = filedialog.askdirectory(title="Select Destination Folder")
    if folder:
        dest_path.set(folder)

def run_organizer():
    src = source_path.get()
    dst = dest_path.get()

    if src == "No folder selected" or dst == "No folder selected":
        messagebox.showwarning("Missing Folder", "Please select both folders first.")
        return

    dry_run = dry_run_var.get()
    ss_move_count,video_move_count,logs = organize_captures(Path(src), Path(dst), dry_run)
   
    if ss_move_count == 0 and video_move_count == 0:
        summary = "Folder is already clean. Nothing to move!"
    else:
        summary = f"Screenshots: {ss_move_count}\nVideo Clips: {video_move_count}"
        if dry_run:
            summary = "[DRY RUN - No files moved]\n\n" + summary

    log_text = "\n".join(logs) if logs else ""
    messagebox.showinfo("Done!", f"{summary}\n\n{log_text}")


# Card container for the two folder rows
card = ctk.CTkFrame(app, corner_radius=12, fg_color="#242424")
card.pack(fill="x", padx=28, pady=(0, 16))

# Source row
src_header = ctk.CTkLabel(
    card, text="CAPTURES FOLDER", font=ctk.CTkFont(size=11, weight="bold"), text_color="#8a8a8a"
)
src_header.pack(anchor="w", padx=16, pady=(14, 4))

src_row = ctk.CTkFrame(card, fg_color="transparent")
src_row.pack(fill="x", padx=16, pady=(0, 12))

src_box = ctk.CTkLabel(
    src_row,
    textvariable=source_path,
    anchor="w",
    fg_color="#1a1a1a",
    corner_radius=6,
    height=34,
    padx=10,
    text_color="#d4d4d4",
    font=ctk.CTkFont(size=12),
)
src_box.pack(side="left", fill="x", expand=True, padx=(0, 8))

src_btn = ctk.CTkButton(src_row, text="Browse", width=80, height=34, command=pick_source)
src_btn.pack(side="right")

# Destination row
dst_header = ctk.CTkLabel(
    card, text="DESTINATION FOLDER", font=ctk.CTkFont(size=11, weight="bold"), text_color="#8a8a8a"
)
dst_header.pack(anchor="w", padx=16, pady=(2, 4))

dst_row = ctk.CTkFrame(card, fg_color="transparent")
dst_row.pack(fill="x", padx=16, pady=(0, 16))

dst_box = ctk.CTkLabel(
    dst_row,
    textvariable=dest_path,
    anchor="w",
    fg_color="#1a1a1a",
    corner_radius=6,
    height=34,
    padx=10,
    text_color="#d4d4d4",
    font=ctk.CTkFont(size=12),
)
dst_box.pack(side="left", fill="x", expand=True, padx=(0, 8))

dst_btn = ctk.CTkButton(dst_row, text="Browse", width=80, height=34, command=pick_dest)
dst_btn.pack(side="right")

# Dry run switch
dry_run_switch = ctk.CTkSwitch(
    app,
    text="Dry Run  (preview only, don't move files)",
    variable=dry_run_var,
    font=ctk.CTkFont(size=13),
)
dry_run_switch.pack(pady=(4, 18))

# Main action button
run_btn = ctk.CTkButton(
    app,
    text="Organize Captures",
    command=run_organizer,
    font=ctk.CTkFont(size=14, weight="bold"),
    height=42,
    width=220,
    corner_radius=8,
    fg_color="#2e8b57",
    hover_color="#256d44",
)
run_btn.pack(pady=(0, 20))

app.mainloop()