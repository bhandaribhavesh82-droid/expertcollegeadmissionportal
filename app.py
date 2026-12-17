import ctypes
import json
import os
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageDraw, ImageFont, ImageTk

dll_path = os.path.abspath("admission.dll")
lib = ctypes.CDLL(dll_path)

lib.add_student.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_float, ctypes.c_char_p]
lib.add_student.restype = ctypes.c_int

lib.search_student.argtypes = [
    ctypes.c_int,
    ctypes.c_char_p,
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_char_p,
    ctypes.POINTER(ctypes.c_int)
]
lib.search_student.restype = ctypes.c_int

lib.allocate_top_student.argtypes = [
    ctypes.POINTER(ctypes.c_int),
    ctypes.c_char_p,
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_char_p
]
lib.allocate_top_student.restype = ctypes.c_int

lib.get_pending_count.restype = ctypes.c_int

DATA_FILE = "students.json"
SLIDES_DIR = "slides"
records = {}

def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(list(records.values()), f, indent=2)

def load_data():
    if not os.path.exists(DATA_FILE):
        return
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            items = json.load(f)
    except Exception:
        return

    for item in items:
        sid = int(item["id"])
        name = item["name"]
        score = float(item["score"])
        branch = item["branch"]
        allocated = bool(item.get("allocated", False))
        records[sid] = {
            "id": sid,
            "name": name,
            "score": score,
            "branch": branch,
            "allocated": allocated
        }
        if not allocated:
            lib.add_student(sid, name.encode("utf-8"), score, branch.encode("utf-8"))

def draw_building_watermark(img):
    width, height = img.size
    wm_path = "watermark.png"
    if os.path.exists(wm_path):
        wm = Image.open(wm_path).convert("RGBA")
        wm = wm.resize((int(width * 0.72), int(height * 0.78)), Image.Resampling.LANCZOS)
        r, g, b, a = wm.split()
        a = a.point(lambda x: int(x * 0.14))
        wm = Image.merge("RGBA", (r, g, b, a))
        layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        layer.paste(wm, ((width - wm.width) // 2, (height - wm.height) // 2), wm)
        return Image.alpha_composite(img, layer)

    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx = width // 2
    base_y = height - 40
    col = (255, 255, 255, 28)
    edge = (255, 255, 255, 42)
    win_col = (255, 240, 190, 22)

    bw = int(width * 0.62)
    bh = int(height * 0.68)
    x0 = cx - bw // 2
    x1 = cx + bw // 2
    y0 = base_y - bh

    d.rectangle([x0, y0 + 90, x1, base_y], fill=col, outline=edge, width=2)
    d.rectangle([x0 - 70, y0 + 180, x0, base_y], fill=col, outline=edge, width=2)
    d.rectangle([x1, y0 + 180, x1 + 70, base_y], fill=col, outline=edge, width=2)
    d.polygon([(cx - 180, y0 + 90), (cx, y0), (cx + 180, y0 + 90)], fill=col, outline=edge)
    d.rectangle([cx - 50, y0 - 45, cx + 50, y0 + 10], fill=col, outline=edge, width=2)
    d.ellipse([cx - 26, y0 - 30, cx + 26, y0 + 22], outline=edge, width=2)

    cols = 10
    step_x = (x1 - x0 - 60) // cols
    for r in range(6):
        wy = y0 + 125 + r * 58
        if wy + 36 < base_y - 70:
            for c in range(cols):
                wx = x0 + 36 + c * step_x
                d.rectangle([wx, wy, wx + 28, wy + 36], fill=win_col, outline=edge, width=1)

    d.rectangle([cx - 60, base_y - 95, cx + 60, base_y], fill=(255, 255, 255, 18), outline=edge, width=2)
    return Image.alpha_composite(img, layer)

def make_campus_background(width, height):
    bg_path = "college_bg.jpg"
    if os.path.exists(bg_path):
        img = Image.open(bg_path).convert("RGBA").resize((width, height), Image.Resampling.LANCZOS)
    else:
        img = Image.new("RGBA", (width, height), (12, 24, 48, 255))
        draw = ImageDraw.Draw(img)
        for y in range(height):
            r = int(10 + 18 * (y / height))
            g = int(22 + 34 * (y / height))
            b = int(48 + 56 * (y / height))
            draw.line([(0, y), (width, y)], fill=(r, g, b, 255))
    overlay = Image.new("RGBA", (width, height), (8, 16, 32, 110))
    img = Image.alpha_composite(img, overlay)
    img = draw_building_watermark(img)
    return img

def build_default_slides(width=620, height=260):
    themes = [
        ("EXPERT COLLEGE CAMPUS", "Modern Architecture • Smart Classrooms • Green Grounds", (18, 52, 96)),
        ("INNOVATION & AI LABS", "High-Performance Computing • Data Science • Robotics", (16, 78, 86)),
        ("CENTRAL LIBRARY", "50,000+ Volumes • Digital Journals • 24/7 Reading Zone", (42, 46, 98)),
        ("SPORTS & STUDENT LIFE", "Inter-College Esports • Athletics • Annual Tech Fest", (78, 42, 74)),
    ]
    slides = []
    try:
        title_font = ImageFont.truetype("arialbd.ttf", 26)
        sub_font = ImageFont.truetype("arial.ttf", 14)
    except Exception:
        title_font = ImageFont.load_default()
        sub_font = ImageFont.load_default()

    for idx, (title, sub, base) in enumerate(themes):
        img = Image.new("RGBA", (width, height), (*base, 255))
        draw = ImageDraw.Draw(img)
        for i in range(6):
            r = 40 + i * 32
            cx = width - 90 - idx * 30
            cy = 70 + idx * 15
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 35), width=2)
        draw.rectangle([28, height - 108, width - 28, height - 28], fill=(0, 0, 0, 115), outline=(255, 255, 255, 80), width=1)
        draw.text((48, height - 92), title, fill=(255, 255, 255, 255), font=title_font)
        draw.text((48, height - 56), sub, fill=(215, 232, 255, 255), font=sub_font)
        slides.append(ImageTk.PhotoImage(img))
    return slides

def load_slideshow_images(width=620, height=260):
    slides = []
    if os.path.isdir(SLIDES_DIR):
        for fname in sorted(os.listdir(SLIDES_DIR)):
            if fname.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                try:
                    im = Image.open(os.path.join(SLIDES_DIR, fname)).convert("RGB")
                    im = im.resize((width, height), Image.Resampling.LANCZOS)
                    slides.append(ImageTk.PhotoImage(im))
                except Exception:
                    pass
    if not slides:
        slides = build_default_slides(width, height)
    return slides

def open_college_portal(student):
    win = tk.Toplevel(root)
    win.title(f"EXPERT COLLEGE - Student Portal ({student['id']})")
    win.geometry("700x580")
    win.configure(bg="#0b1528")
    win.resizable(False, False)

    tk.Label(win, text="EXPERT COLLEGE", font=("Segoe UI", 20, "bold"), bg="#0b1528", fg="#facc15").pack(pady=(14, 2))
    tk.Label(win, text="Founded by Bhavesh Singh Bhandari  •  Excellence in Technology & Science", font=("Segoe UI", 10), bg="#0b1528", fg="#cbd5e1").pack(pady=(0, 10))

    slide_label = tk.Label(win, bg="#0b1528", bd=2, relief="solid")
    slide_label.pack(pady=6)

    slides = load_slideshow_images(620, 260)
    win._slides = slides
    state = {"idx": 0}

    def next_slide():
        if not win.winfo_exists():
            return
        slide_label.config(image=slides[state["idx"]])
        state["idx"] = (state["idx"] + 1) % len(slides)
        win.after(2800, next_slide)

    next_slide()

    info = tk.Frame(win, bg="#13223d", highlightbackground="#334155", highlightthickness=1, padx=18, pady=12)
    info.pack(fill="x", padx=40, pady=12)

    status = "Seat Allocated" if student["allocated"] else "Waiting in Merit Heap"
    tk.Label(info, text=f"Student: {student['name']}  |  ID: {student['id']}  |  Score: {student['score']:.2f}%  |  Branch: {student['branch']}  |  Status: {status}", font=("Segoe UI", 9, "bold"), bg="#13223d", fg="#38bdf8").pack(anchor="w", pady=(0, 8))

    college_details = (
        "Institution: EXPERT COLLEGE\n"
        "Founder & Chairman: Bhavesh Singh Bhandari\n"
        "Programs Offered: BCA (AI & DS), B.Tech (CSE / IT), Data Science, Robotics\n"
        "Highlights: 100% Smart Labs, Industry Mentorship, Dedicated Placement Cell, Innovation Hub"
    )
    tk.Label(info, text=college_details, justify="left", font=("Segoe UI", 10), bg="#13223d", fg="#e2e8f0").pack(anchor="w")

    tk.Button(win, text="Close Window", bg="#2563eb", fg="white", font=("Segoe UI", 9, "bold"), width=18, relief="flat", command=win.destroy).pack(pady=8)

def refresh_tree():
    for row in tree.get_children():
        tree.delete(row)
    for item in records.values():
        status = "Allocated" if item["allocated"] else "Pending"
        tree.insert("", tk.END, values=(item["id"], item["name"], f"{item['score']:.2f}", item["branch"], status))

def update_status():
    lbl_pending.config(text=f"Pending in Max Heap: {lib.get_pending_count()}  |  Total Saved: {len(records)}")

def register_student():
    try:
        sid = int(entry_id.get().strip())
        name = entry_name.get().strip()
        score = float(entry_score.get().strip())
        branch = combo_branch.get().strip()
        if not name or not branch:
            messagebox.showwarning("Input Error", "Fill all fields.")
            return
    except ValueError:
        messagebox.showerror("Input Error", "ID must be an integer and Score must be a number.")
        return

    if sid in records:
        messagebox.showerror("Duplicate ID", f"Student ID {sid} already exists.")
        return

    res = lib.add_student(sid, name.encode("utf-8"), score, branch.encode("utf-8"))
    if res == 1:
        records[sid] = {"id": sid, "name": name, "score": score, "branch": branch, "allocated": False}
        save_data()
        refresh_tree()
        update_status()
        entry_id.delete(0, tk.END)
        entry_name.delete(0, tk.END)
        entry_score.delete(0, tk.END)
        messagebox.showinfo("Saved", f"Registered {name} (ID: {sid}).")
    else:
        messagebox.showerror("Duplicate ID", f"Student ID {sid} already exists.")

def search_by_id():
    try:
        sid = int(entry_search.get().strip())
    except ValueError:
        messagebox.showerror("Input Error", "Enter a valid integer ID.")
        return

    name_buf = ctypes.create_string_buffer(50)
    branch_buf = ctypes.create_string_buffer(20)
    score_val = ctypes.c_float()
    alloc_val = ctypes.c_int()

    found = lib.search_student(sid, name_buf, ctypes.byref(score_val), branch_buf, ctypes.byref(alloc_val))
    if found:
        status = "Allocated" if alloc_val.value == 1 else "Waiting in Merit Heap"
        lbl_result.config(text=f"ID: {sid} | {name_buf.value.decode()} | {score_val.value:.2f}% | {branch_buf.value.decode()} | {status}", fg="#86efac")
    elif sid in records:
        r = records[sid]
        status = "Allocated" if r["allocated"] else "Waiting in Merit Heap"
        lbl_result.config(text=f"ID: {sid} | {r['name']} | {r['score']:.2f}% | {r['branch']} | {status}", fg="#86efac")
    else:
        lbl_result.config(text=f"No student found with ID {sid}.", fg="#fca5a5")

def open_selected_portal():
    selected = tree.selection()
    if selected:
        sid = int(tree.item(selected[0], "values")[0])
        if sid in records:
            open_college_portal(records[sid])
            return
    try:
        sid = int(entry_search.get().strip())
        if sid in records:
            open_college_portal(records[sid])
            return
    except ValueError:
        pass
    messagebox.showinfo("Select Student", "Select a row in the table or enter a valid Student ID first.")

def allocate_seat():
    out_id = ctypes.c_int()
    name_buf = ctypes.create_string_buffer(50)
    score_val = ctypes.c_float()
    branch_buf = ctypes.create_string_buffer(20)

    res = lib.allocate_top_student(ctypes.byref(out_id), name_buf, ctypes.byref(score_val), branch_buf)
    if res:
        sid = out_id.value
        if sid in records:
            records[sid]["allocated"] = True
        save_data()
        refresh_tree()
        update_status()
        messagebox.showinfo("Seat Allocated", f"Allocated seat to {name_buf.value.decode()} ({score_val.value:.2f}%).")
    else:
        messagebox.showinfo("Queue Empty", "No pending students in the Max Heap.")

root = tk.Tk()
root.title("EXPERT COLLEGE")
root.geometry("920x640")
root.minsize(920, 640)

is_fullscreen = {"val": False}
bg_photo_ref = {"img": None}

canvas = tk.Canvas(root, highlightthickness=0)
canvas.pack(fill="both", expand=True)

bg_item = canvas.create_image(0, 0, anchor="nw")
title_item = canvas.create_text(460, 38, text="EXPERT COLLEGE", font=("Segoe UI", 24, "bold"), fill="#facc15")
sub_item = canvas.create_text(460, 66, text="Admission Portal  •  Founder: Bhavesh Singh Bhandari", font=("Segoe UI", 10), fill="#e2e8f0")

btn_fs = tk.Button(canvas, text="Full Screen (F11)", bg="#1e3a5f", fg="#facc15", font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=4)
fs_item = canvas.create_window(835, 36, window=btn_fs)

panel_reg = tk.Frame(canvas, bg="#0f1f3a", highlightbackground="#475569", highlightthickness=1, padx=14, pady=10)
reg_item = canvas.create_window(460, 150, window=panel_reg, width=840, height=130)

tk.Label(panel_reg, text="Application ID", bg="#0f1f3a", fg="#cbd5e1", font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w", padx=6, pady=4)
entry_id = tk.Entry(panel_reg, width=18, bg="#1e3254", fg="#ffffff", insertbackground="#ffffff", relief="flat")
entry_id.grid(row=0, column=1, padx=6, pady=4, ipady=3)

tk.Label(panel_reg, text="Student Name", bg="#0f1f3a", fg="#cbd5e1", font=("Segoe UI", 9)).grid(row=0, column=2, sticky="w", padx=6, pady=4)
entry_name = tk.Entry(panel_reg, width=22, bg="#1e3254", fg="#ffffff", insertbackground="#ffffff", relief="flat")
entry_name.grid(row=0, column=3, padx=6, pady=4, ipady=3)

tk.Label(panel_reg, text="Score (%)", bg="#0f1f3a", fg="#cbd5e1", font=("Segoe UI", 9)).grid(row=1, column=0, sticky="w", padx=6, pady=4)
entry_score = tk.Entry(panel_reg, width=18, bg="#1e3254", fg="#ffffff", insertbackground="#ffffff", relief="flat")
entry_score.grid(row=1, column=1, padx=6, pady=4, ipady=3)

tk.Label(panel_reg, text="Branch", bg="#0f1f3a", fg="#cbd5e1", font=("Segoe UI", 9)).grid(row=1, column=2, sticky="w", padx=6, pady=4)
combo_branch = ttk.Combobox(panel_reg, values=["CSE", "AI & DS", "IT", "ECE", "ME"], width=19, state="readonly")
combo_branch.set("CSE")
combo_branch.grid(row=1, column=3, padx=6, pady=4)

tk.Button(panel_reg, text="Add & Save Student", bg="#2563eb", fg="white", font=("Segoe UI", 9, "bold"), width=20, relief="flat", command=register_student).grid(row=0, column=4, rowspan=2, padx=18, ipady=8)

panel_search = tk.Frame(canvas, bg="#0f1f3a", highlightbackground="#475569", highlightthickness=1, padx=14, pady=8)
search_item = canvas.create_window(460, 265, window=panel_search, width=840, height=78)

tk.Label(panel_search, text="Student ID:", bg="#0f1f3a", fg="#cbd5e1", font=("Segoe UI", 9)).grid(row=0, column=0, padx=6)
entry_search = tk.Entry(panel_search, width=18, bg="#1e3254", fg="#ffffff", insertbackground="#ffffff", relief="flat")
entry_search.grid(row=0, column=1, padx=6, ipady=3)
tk.Button(panel_search, text="Search ID (Hash Map)", bg="#0d9488", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, command=search_by_id).grid(row=0, column=2, padx=6)
tk.Button(panel_search, text="Open Student Portal", bg="#f59e0b", fg="#0b1528", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, command=open_selected_portal).grid(row=0, column=3, padx=6)

lbl_result = tk.Label(panel_search, text="Double-click any student below or enter an ID to open EXPERT COLLEGE info.", bg="#0f1f3a", fg="#94a3b8", font=("Segoe UI", 9))
lbl_result.grid(row=1, column=0, columnspan=4, sticky="w", padx=6, pady=(6, 0))

panel_table = tk.Frame(canvas, bg="#0f1f3a", highlightbackground="#475569", highlightthickness=1, padx=14, pady=10)
table_item = canvas.create_window(460, 465, window=panel_table, width=840, height=295)

top_bar = tk.Frame(panel_table, bg="#0f1f3a")
top_bar.pack(fill="x", pady=(0, 8))

tk.Button(top_bar, text="Allocate Next Top Student (Max Heap)", bg="#16a34a", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, command=allocate_seat).pack(side="left")
lbl_pending = tk.Label(top_bar, text="Pending in Max Heap: 0  |  Total Saved: 0", bg="#0f1f3a", fg="#e2e8f0", font=("Segoe UI", 9, "bold"))
lbl_pending.pack(side="right")

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", background="#162847", foreground="#f8fafc", fieldbackground="#162847", rowheight=26, borderwidth=0)
style.configure("Treeview.Heading", background="#1e3a5f", foreground="#facc15", font=("Segoe UI", 9, "bold"))
style.map("Treeview", background=[("selected", "#2563eb")])

columns = ("ID", "Name", "Score", "Branch", "Status")
tree = ttk.Treeview(panel_table, columns=columns, show="headings", height=8)
for col, w in zip(columns, (100, 240, 120, 140, 160)):
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=w)
tree.pack(fill="both", expand=True)
tree.bind("<Double-1>", lambda e: open_selected_portal())

def render_layout(event=None):
    w = canvas.winfo_width()
    h = canvas.winfo_height()
    if w < 100 or h < 100:
        return
    bg_img = make_campus_background(w, h)
    bg_photo_ref["img"] = ImageTk.PhotoImage(bg_img)
    canvas.itemconfig(bg_item, image=bg_photo_ref["img"])
    canvas.coords(title_item, w // 2, 38)
    canvas.coords(sub_item, w // 2, 66)
    canvas.coords(fs_item, w - 85, 36)
    pw = min(980, w - 80)
    canvas.coords(reg_item, w // 2, 152)
    canvas.itemconfig(reg_item, width=pw, height=126)
    canvas.coords(search_item, w // 2, 268)
    canvas.itemconfig(search_item, width=pw, height=78)
    th = max(260, h - 350)
    canvas.coords(table_item, w // 2, 326 + th // 2)
    canvas.itemconfig(table_item, width=pw, height=th)

def toggle_fullscreen(event=None):
    is_fullscreen["val"] = not is_fullscreen["val"]
    root.attributes("-fullscreen", is_fullscreen["val"])
    btn_fs.config(text="Exit Full Screen" if is_fullscreen["val"] else "Full Screen (F11)")

def exit_fullscreen(event=None):
    if is_fullscreen["val"]:
        is_fullscreen["val"] = False
        root.attributes("-fullscreen", False)
        btn_fs.config(text="Full Screen (F11)")

btn_fs.config(command=toggle_fullscreen)
root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", exit_fullscreen)
canvas.bind("<Configure>", render_layout)

load_data()
refresh_tree()
update_status()

root.mainloop()