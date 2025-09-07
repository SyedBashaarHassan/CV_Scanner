import tkinter as tk
from tkinter import filedialog, messagebox
from CV_scanner import CVScanner
from Analizer import Analyzer
from condition_check import check_designation   # ✅ add this line
import json


import json
roles_file = "roles.json"
roles = {}

# ========== Functions ==========
def add_skill_box():
    entry = tk.Entry(skills_frame, width=30)
    entry.pack(pady=2)
    skill_entries.append(entry)

def add_tool_box():
    entry = tk.Entry(tools_frame, width=30)
    entry.pack(pady=2)
    tool_entries.append(entry)

def add_degree_box():
    entry = tk.Entry(degrees_frame, width=30)
    entry.pack(pady=2)
    degree_entries.append(entry)

def add_designation():
    name = designation_entry.get().strip()
    try:
        experience = int(experience_entry.get().strip())
    except ValueError:
        messagebox.showerror("Invalid Input", "Experience must be a number.")
        return

    if not name:
        messagebox.showerror("Missing Data", "Designation name required.")
        return

    skills = [e.get().strip().lower() for e in skill_entries if e.get().strip()]
    tools = [e.get().strip().lower() for e in tool_entries if e.get().strip()]
    degrees = [e.get().strip().lower() for e in degree_entries if e.get().strip()]

    roles[name] = {
        "skills": skills,
        "tools": tools,
        "degrees": degrees,
        "experience": experience
    }

    messagebox.showinfo("Added", f"Designation '{name}' added.")

    # Clear inputs
    designation_entry.delete(0, tk.END)
    experience_entry.delete(0, tk.END)
    for lst in [skill_entries, tool_entries, degree_entries]:
        for entry in lst:
            entry.destroy()
        lst.clear()

def classify_cv():
    file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if not file_path:
        return

    scanner = CVScanner(file_path)
    analyzer = Analyzer(scanner.text)

    extracted_skills = analyzer.extract_skills()
    extracted_tools = analyzer.extract_tools()
    extracted_degrees = analyzer.extract_degrees()
    experience = analyzer.extract_experience()

    result = check_designation(
        extracted_skills,
        extracted_tools,
        extracted_degrees,
        experience,
        roles
    )

    result_output.config(
        text=f"Classified as: {result}\n\nSkills: {', '.join(extracted_skills)}\nTools: {', '.join(extracted_tools)}\nDegrees: {', '.join(extracted_degrees)}\nExperience: {experience} years",
        fg="green" if result != "No suitable designation found" else "red"
    )

# ========== GUI ==========

root = tk.Tk()
root.title("CV Designation Classifier")
root.geometry("700x700")
root.config(bg="#f4f4f4")

title_label = tk.Label(root, text="CV Designation Classifier", font=("Helvetica", 18, "bold"), bg="#f4f4f4")
title_label.pack(pady=15)

form_frame = tk.Frame(root, bg="#ffffff", padx=15, pady=15)
form_frame.pack(padx=20, pady=10, fill="x")

tk.Label(form_frame, text="Designation Name:", font=("Helvetica", 10), bg="#ffffff").grid(row=0, column=0, sticky="w")
designation_entry = tk.Entry(form_frame, width=40)
designation_entry.grid(row=0, column=1, pady=5)

tk.Label(form_frame, text="Min Experience (years):", font=("Helvetica", 10), bg="#ffffff").grid(row=1, column=0, sticky="w")
experience_entry = tk.Entry(form_frame, width=40)
experience_entry.grid(row=1, column=1, pady=5)

# --- Skills Section ---
tk.Label(form_frame, text="Required Skills:", font=("Helvetica", 10, "bold"), bg="#ffffff").grid(row=2, column=0, sticky="w")
skills_frame = tk.Frame(form_frame, bg="#ffffff")
skills_frame.grid(row=2, column=1, sticky="w")
skill_entries = []
add_skill_box()
tk.Button(form_frame, text="+", command=add_skill_box, bg="#007acc", fg="white").grid(row=2, column=2)

# --- Tools Section ---
tk.Label(form_frame, text="Required Tools:", font=("Helvetica", 10, "bold"), bg="#ffffff").grid(row=3, column=0, sticky="w")
tools_frame = tk.Frame(form_frame, bg="#ffffff")
tools_frame.grid(row=3, column=1, sticky="w")
tool_entries = []
add_tool_box()
tk.Button(form_frame, text="+", command=add_tool_box, bg="#007acc", fg="white").grid(row=3, column=2)

# --- Degrees Section ---
tk.Label(form_frame, text="Required Degrees:", font=("Helvetica", 10, "bold"), bg="#ffffff").grid(row=4, column=0, sticky="w")
degrees_frame = tk.Frame(form_frame, bg="#ffffff")
degrees_frame.grid(row=4, column=1, sticky="w")
degree_entries = []
add_degree_box()
tk.Button(form_frame, text="+", command=add_degree_box, bg="#007acc", fg="white").grid(row=4, column=2)

# --- Buttons ---
tk.Button(form_frame, text="Add Designation", command=add_designation, bg="#28a745", fg="white", width=20).grid(row=5, columnspan=3, pady=10)

# --- Upload CV ---
tk.Button(root, text="Upload CV & Classify", command=classify_cv, bg="#17a2b8", fg="white", width=30).pack(pady=15)

# --- Output Result ---
result_output = tk.Label(root, text="", font=("Helvetica", 11), bg="#f4f4f4", wraplength=600, justify="left")
result_output.pack(pady=10)

root.mainloop()
