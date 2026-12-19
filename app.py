import os
from pathlib import Path
from tkinter import filedialog
import customtkinter as ctk
from main import organize_captures

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Capture Organizer")
app.geometry("560x505")
app.resizable(False, False)
app.configure(fg_color="#141416")

source_path = ctk.StringVar(value="")
dest_path = ctk.StringVar(value="")
dry_run_var = ctk.BooleanVar(value=True)


def shorten_path(path_str, max_len=46):
    return path_str if len(path_str) <= max_len else "..." + path_str[-(max_len - 3):]


def pick_source():
    folder = filedialog.askdirectory(title="Select Captures Folder")
    if folder:
        source_path.set(folder)
        src_box.configure(text=shorten_path(folder), text_color="#f4f4f5")
        error_label.configure(text="")


def pick_dest():
    folder = filedialog.askdirectory(title="Select Destination Folder")
    if folder:
        dest_path.set(folder)
        dst_box.configure(text=shorten_path(folder), text_color="#f4f4f5")
        error_label.configure(text="")


def update_mode_ui():
    if dry_run_var.get():
        run_btn.configure(
            text="Preview Organization",
            fg_color="#2563eb",
            hover_color="#1d4ed8",
        )
    else:
        run_btn.configure(
            text="Organize Captures",
            fg_color="#10b981",
            hover_color="#059669",
        )


def show_results(ss_count, video_count, logs, dry_run):
    popup = ctk.CTkToplevel(app)
    popup.title("Dry Run Preview" if dry_run else "Organization Complete")
    popup.geometry("720x510")
    popup.configure(fg_color="#141416")
    popup.grab_set()
    popup.after(100, popup.lift)

    header = ctk.CTkFrame(popup, fg_color="transparent")
    header.pack(fill="x", padx=24, pady=(20, 14))

    ctk.CTkLabel(
        header,
        text="Dry Run Preview" if dry_run else "Organization Complete",
        font=ctk.CTkFont(size=20, weight="bold"),
        text_color="#f4f4f5",
    ).pack(anchor="w")

    ctk.CTkLabel(
        header,
        text="No files were moved." if dry_run else "All matched files have been moved.",
        font=ctk.CTkFont(size=12),
        text_color="#8e8e93",
    ).pack(anchor="w", pady=(2, 0))

    stats_frame = ctk.CTkFrame(popup, fg_color="transparent")
    stats_frame.pack(fill="x", padx=24, pady=(0, 16))
    stats_frame.grid_columnconfigure((0, 1), weight=1)

    ss_card = ctk.CTkFrame(
        stats_frame, fg_color="#1c1c1f", corner_radius=10, border_width=1, border_color="#2a2a2e"
    )
    ss_card.grid(row=0, column=0, sticky="ew", padx=(0, 6))
    ctk.CTkLabel(
        ss_card, text="SCREENSHOTS", font=ctk.CTkFont(size=10, weight="bold"), text_color="#8e8e93"
    ).pack(anchor="w", padx=16, pady=(10, 0))
    ss_num_label = ctk.CTkLabel(
        ss_card, text="0", font=ctk.CTkFont(size=24, weight="bold"), text_color="#f4f4f5"
    )
    ss_num_label.pack(anchor="w", padx=16, pady=(0, 10))

    vid_card = ctk.CTkFrame(
        stats_frame, fg_color="#1c1c1f", corner_radius=10, border_width=1, border_color="#2a2a2e"
    )
    vid_card.grid(row=0, column=1, sticky="ew", padx=(6, 0))
    ctk.CTkLabel(
        vid_card, text="VIDEO CLIPS", font=ctk.CTkFont(size=10, weight="bold"), text_color="#8e8e93"
    ).pack(anchor="w", padx=16, pady=(10, 0))
    vid_num_label = ctk.CTkLabel(
        vid_card, text="0", font=ctk.CTkFont(size=24, weight="bold"), text_color="#f4f4f5"
    )
    vid_num_label.pack(anchor="w", padx=16, pady=(0, 10))

    files_label = ctk.CTkLabel(
        popup,
        text="FILES (0)",
        font=ctk.CTkFont(size=11, weight="bold"),
        text_color="#8e8e93",
    )
    files_label.pack(anchor="w", padx=26, pady=(0, 6))

    list_frame = ctk.CTkScrollableFrame(
        popup,
        fg_color="#18181b",
        corner_radius=12,
        border_width=1,
        border_color="#27272a",
        scrollbar_button_color="#2e2e34",
        scrollbar_button_hover_color="#45454d",
    )
    list_frame.pack(fill="both", expand=True, padx=24, pady=(0, 16))

    if not logs:
        ctk.CTkLabel(
            list_frame,
            text="Nothing to move. Folder is already clean.",
            font=ctk.CTkFont(size=13),
            text_color="#8e8e93",
        ).pack(pady=40)
    else:
        video_exts = (".mp4", ".mkv", ".mov", ".avi", ".webm")
        prefixes = ("[DRY RUN]: ", "[DRY RUN] ", "[MOVED]: ", "[MOVED] ")
        max_display = 100
        display_logs = logs[:max_display]
        total_display = len(display_logs)

        # Adaptive delay: ~140ms per item for small lists, down to 15ms for big batches
        delay_ms = max(15, min(140, 900 // total_display))
        state = {"ss": 0, "vid": 0}

        def add_next_card(idx=0):
            if not popup.winfo_exists():
                return

            if idx >= total_display:
                ss_num_label.configure(text=str(ss_count))
                vid_num_label.configure(text=str(video_count))
                files_label.configure(text=f"FILES ({ss_count + video_count})")

                if len(logs) > max_display:
                    ctk.CTkLabel(
                        list_frame,
                        text=f"+ {len(logs) - max_display} more files...",
                        font=ctk.CTkFont(size=12),
                        text_color="#8e8e93",
                    ).pack(pady=10)
                return

            clean = display_logs[idx]
            for prefix in prefixes:
                clean = clean.replace(prefix, "")
            clean = clean.strip()

            if "---->" in clean:
                src_name, dst_path_str = [p.strip() for p in clean.split("---->", 1)]
                dest_folder = Path(dst_path_str).parent.as_posix().replace("/", " / ")
            else:
                src_name = clean
                dest_folder = ""

            is_video = src_name.lower().endswith(video_exts)
            tag_text = "VID" if is_video else "IMG"

            row = ctk.CTkFrame(
                list_frame,
                fg_color="#202024",
                corner_radius=8,
                border_width=1,
                border_color="#2c2c32",
            )
            row.pack(fill="x", padx=6, pady=(6 if idx == 0 else 4, 4))

            ctk.CTkLabel(
                row,
                text=tag_text,
                fg_color="#2b2b31",
                text_color="#d4d4d8",
                corner_radius=6,
                width=42,
                height=24,
                font=ctk.CTkFont(size=10, weight="bold"),
            ).pack(side="left", padx=(10, 12), pady=10, anchor="n")

            info_col = ctk.CTkFrame(row, fg_color="transparent")
            info_col.pack(side="left", fill="x", expand=True, pady=8, padx=(0, 10))

            ctk.CTkLabel(
                info_col,
                text=src_name,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#f4f4f5",
                anchor="w",
                justify="left",
                wraplength=540,
            ).pack(anchor="w")

            if dest_folder:
                ctk.CTkLabel(
                    info_col,
                    text=f"-> {dest_folder}",
                    font=ctk.CTkFont(size=11),
                    text_color="#9ca3af",
                    anchor="w",
                    justify="left",
                    wraplength=540,
                ).pack(anchor="w", pady=(2, 0))

            # Tick counters up in sync with each card
            if len(logs) <= max_display:
                if is_video:
                    state["vid"] = min(state["vid"] + 1, video_count)
                else:
                    state["ss"] = min(state["ss"] + 1, ss_count)
                cur_ss, cur_vid = state["ss"], state["vid"]
            else:
                progress = (idx + 1) / total_display
                cur_ss = int(ss_count * progress)
                cur_vid = int(video_count * progress)

            ss_num_label.configure(text=str(cur_ss))
            vid_num_label.configure(text=str(cur_vid))
            files_label.configure(text=f"FILES ({cur_ss + cur_vid})")

            popup.after(delay_ms, lambda: add_next_card(idx + 1))

        # Brief pause so the window finishes rendering before cards cascade in
        popup.after(120, add_next_card)

    footer = ctk.CTkFrame(popup, fg_color="transparent")
    footer.pack(fill="x", padx=24, pady=(0, 18))

    def open_dest_folder():
        folder = dest_path.get()
        if os.path.isdir(folder):
            os.startfile(folder)

    ctk.CTkButton(
        footer,
        text="Open Destination",
        width=145,
        height=36,
        corner_radius=8,
        fg_color="#27272a",
        hover_color="#3f3f46",
        text_color="#e4e4e7",
        command=open_dest_folder,
    ).pack(side="left")

    ctk.CTkButton(
        footer,
        text="Close",
        width=110,
        height=36,
        corner_radius=8,
        fg_color="#10b981" if not dry_run else "#2563eb",
        hover_color="#059669" if not dry_run else "#1d4ed8",
        font=ctk.CTkFont(size=13, weight="bold"),
        command=popup.destroy,
    ).pack(side="right")

def run_organizer():
    src = source_path.get()
    dst = dest_path.get()

    if not src or not dst:
        error_label.configure(text="Please select both a Captures folder and a Destination folder.")
        return

    error_label.configure(text="")
    dry_run = dry_run_var.get()
    ss_move_count, video_move_count, logs = organize_captures(Path(src), Path(dst), dry_run)
    show_results(ss_move_count, video_move_count, logs, dry_run)


# Main window layout
main_header = ctk.CTkFrame(app, fg_color="transparent")
main_header.pack(fill="x", padx=28, pady=(24, 18))

ctk.CTkLabel(
    main_header,
    text="Capture Organizer",
    font=ctk.CTkFont(size=22, weight="bold"),
    text_color="#f4f4f5",
).pack(anchor="w")

ctk.CTkLabel(
    main_header,
    text="Sort game screenshots and clips into folders by game name",
    text_color="#8e8e93",
    font=ctk.CTkFont(size=12),
).pack(anchor="w", pady=(2, 0))

card = ctk.CTkFrame(
    app,
    corner_radius=12,
    fg_color="#1c1c1f",
    border_width=1,
    border_color="#2a2a2e",
)
card.pack(fill="x", padx=28, pady=(0, 12))

ctk.CTkLabel(
    card, text="CAPTURES FOLDER", font=ctk.CTkFont(size=10, weight="bold"), text_color="#8e8e93"
).pack(anchor="w", padx=18, pady=(16, 6))

src_row = ctk.CTkFrame(card, fg_color="transparent")
src_row.pack(fill="x", padx=18, pady=(0, 14))

src_input_wrap = ctk.CTkFrame(
    src_row, fg_color="#121214", corner_radius=8, border_width=1, border_color="#27272a", height=38
)
src_input_wrap.pack(side="left", fill="x", expand=True, padx=(0, 10))
src_input_wrap.pack_propagate(False)

src_box = ctk.CTkLabel(
    src_input_wrap,
    text="No folder selected",
    anchor="w",
    text_color="#6b7280",
    font=ctk.CTkFont(size=12),
)
src_box.pack(fill="both", expand=True, padx=12)

ctk.CTkButton(
    src_row,
    text="Browse",
    width=88,
    height=38,
    corner_radius=8,
    fg_color="#27272a",
    hover_color="#3f3f46",
    text_color="#e4e4e7",
    font=ctk.CTkFont(size=12, weight="bold"),
    command=pick_source,
).pack(side="right")

ctk.CTkLabel(
    card, text="DESTINATION FOLDER", font=ctk.CTkFont(size=10, weight="bold"), text_color="#8e8e93"
).pack(anchor="w", padx=18, pady=(2, 6))

dst_row = ctk.CTkFrame(card, fg_color="transparent")
dst_row.pack(fill="x", padx=18, pady=(0, 18))

dst_input_wrap = ctk.CTkFrame(
    dst_row, fg_color="#121214", corner_radius=8, border_width=1, border_color="#27272a", height=38
)
dst_input_wrap.pack(side="left", fill="x", expand=True, padx=(0, 10))
dst_input_wrap.pack_propagate(False)

dst_box = ctk.CTkLabel(
    dst_input_wrap,
    text="No folder selected",
    anchor="w",
    text_color="#6b7280",
    font=ctk.CTkFont(size=12),
)
dst_box.pack(fill="both", expand=True, padx=12)

ctk.CTkButton(
    dst_row,
    text="Browse",
    width=88,
    height=38,
    corner_radius=8,
    fg_color="#27272a",
    hover_color="#3f3f46",
    text_color="#e4e4e7",
    font=ctk.CTkFont(size=12, weight="bold"),
    command=pick_dest,
).pack(side="right")

toggle_card = ctk.CTkFrame(
    app,
    corner_radius=12,
    fg_color="#1c1c1f",
    border_width=1,
    border_color="#2a2a2e",
)
toggle_card.pack(fill="x", padx=28, pady=(0, 10))

toggle_text_col = ctk.CTkFrame(toggle_card, fg_color="transparent")
toggle_text_col.pack(side="left", padx=18, pady=12)

ctk.CTkLabel(
    toggle_text_col,
    text="Dry Run Mode",
    font=ctk.CTkFont(size=13, weight="bold"),
    text_color="#f4f4f5",
).pack(anchor="w")

ctk.CTkLabel(
    toggle_text_col,
    text="Preview where files will go without moving anything",
    font=ctk.CTkFont(size=11),
    text_color="#8e8e93",
).pack(anchor="w")

dry_run_switch = ctk.CTkSwitch(
    toggle_card,
    text="",
    width=46,
    variable=dry_run_var,
    command=update_mode_ui,
    progress_color="#3b82f6",
    button_color="#f4f4f5",
    button_hover_color="#e4e4e7",
)
dry_run_switch.pack(side="right", padx=18)

error_label = ctk.CTkLabel(
    app,
    text="",
    text_color="#f87171",
    font=ctk.CTkFont(size=11),
    height=18,
)
error_label.pack(pady=(0, 8))

run_btn = ctk.CTkButton(
    app,
    text="Preview Organization",
    command=run_organizer,
    font=ctk.CTkFont(size=14, weight="bold"),
    height=48,
    corner_radius=10,
    fg_color="#2563eb",
    hover_color="#1d4ed8",
)
run_btn.pack(fill="x", padx=28, pady=(0, 20))

app.mainloop()