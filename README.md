# EXPERT COLLEGE — Admission Management System

A hybrid desktop admission portal combining a **C backend engine** (`admission.dll`) for fast data structures with a **Python Tkinter GUI** (`app.py`).

**Founder / Team Lead:** Bhavesh Singh Bhandari  
**Team Members:** Harsh Pandey, Aryan Bisht, Abhash Singh Bora  
**Course:** BCA (AI & DS) — PBL Final Phase, GEHU

## Features
- **Instant Student Lookup ($O(1)$):** Custom **Hash Map** in C prevents duplicate IDs and searches records in constant time.
- **Merit-Based Seat Allocation ($O(\log n)$):** Binary **Max Heap** automatically extracts the highest-scoring pending student.
- **Persistent Storage:** All registrations and seat allocations are saved in `students.json` and reloaded automatically on startup.
- **Interactive Student Portal:** Double-click any student (or enter their ID) to open the **EXPERT COLLEGE** info window with an auto-changing slideshow.
- **Modern UI:** Campus background with a faded building watermark and Full-Screen toggle (`F11` / `Esc`).

## How to Run Locally
1. Install Pillow (if not already installed):
   ```bash
   pip install pillow
