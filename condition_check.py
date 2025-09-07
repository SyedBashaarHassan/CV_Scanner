import tkinter as tk
from tkinter import filedialog, messagebox
from CV_scanner import CVScanner
from Analizer import Analyzer
import json

roles_file = "roles.json"
roles = {}

# ========== Role Persistence ==========
def load_roles():
    global roles
    try:
        with open(roles_file, "r") as f:
            roles = json.load(f)
    except FileNotFoundError:
        roles = {}

def save_roles():
    with open(roles_file, "w") as f:
        json.dump(roles, f, indent=4)

# ========== GUI Functions ==========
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
        min_exp = int(min_experience_entry.get().strip()) if min_experience_entry.get().strip() else 0
        max_exp = int(max_experience_entry.get().strip()) if max_experience_entry.get().strip() else 999
    except ValueError:
        messagebox.showerror("Invalid Input", "Experience must be numbers.")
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
        "experience": {"min": min_exp, "max": max_exp}
    }

    save_roles()
    messagebox.showinfo("Added", f"Designation '{name}' added.")

    # Clear inputs
    designation_entry.delete(0, tk.END)
    min_experience_entry.delete(0, tk.END)
    max_experience_entry.delete(0, tk.END)
    for lst in [skill_entries, tool_entries, degree_entries]:
        for entry in lst:
            entry.destroy()
        lst.clear()
def check_designation(skills, tools, degrees, experience, roles):
    best_match = {"role": "No suitable designation found", "score": 0, "details": {}}

    for role, criteria in roles.items():
        # Lowercase everything for comparison
        required_skills = [s.lower() for s in criteria.get("skills", [])]
        required_tools = [t.lower() for t in criteria.get("tools", [])]
        required_degrees = [d.lower() for d in criteria.get("degrees", [])]
        exp_range = criteria.get("experience", {"min": 0, "max": 100})

        # Matches
        skills_match = (
            sum(1 for s in skills if s.lower() in required_skills) / len(required_skills) * 100
            if required_skills else 100
        )
        tools_match = (
            sum(1 for t in tools if t.lower() in required_tools) / len(required_tools) * 100
            if required_tools else 100
        )
        degrees_match = (
            sum(1 for d in degrees if d.lower() in required_degrees) / len(required_degrees) * 100
            if required_degrees else 100
        )
        experience_match = exp_range["min"] <= experience <= exp_range["max"]

        # Overall score (weighted average)
        score = (skills_match + tools_match + degrees_match) / 3
        if not experience_match:
            score *= 0.8  # penalize if experience is outside range

        # Save best role
        if score > best_match["score"]:
            best_match = {
                "role": role,
                "score": round(score, 2),
                "details": {
                    "skills_match": round(skills_match, 2),
                    "tools_match": round(tools_match, 2),
                    "degrees_match": round(degrees_match, 2),
                    "experience_match": experience_match
                }
            }

    return best_match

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

    if result["role"] == "No suitable designation found":
        result_output.config(
            text="No suitable designation found.",
            fg="red"
        )
    else:
        details = result["details"]
        result_output.config(
            text=(
                f"Classified as: {result['role']} (Score: {result['score']}%)\n\n"
                f"Skills Match: {details['skills_match']}%\n"
                f"Tools Match: {details['tools_match']}%\n"
                f"Degrees Match: {details['degrees_match']}%\n"
                f"Experience: {'OK' if details['experience_match'] else 'Not matching'}"
            ),
            fg="green"
        )

# ========== GUI ==========
root = tk.Tk()
root.title("CV Designation Classifier")
root.geometry("750x750")
root.config(bg="#f4f4f4")

title_label = tk.Label(root, text="CV Designation Classifier", font=("Helvetica", 18, "bold"), bg="#f4f4f4")
title_label.pack(pady=15)

form_frame = tk.Frame(root, bg="#ffffff", padx=15, pady=15)
form_frame.pack(padx=20, pady=10, fill="x")

# --- Designation Inputs ---
tk.Label(form_frame, text="Designation Name:", bg="#ffffff").grid(row=0, column=0, sticky="w")
designation_entry = tk.Entry(form_frame, width=40)
designation_entry.grid(row=0, column=1, pady=5)

tk.Label(form_frame, text="Min Experience (years):", bg="#ffffff").grid(row=1, column=0, sticky="w")
min_experience_entry = tk.Entry(form_frame, width=40)
min_experience_entry.grid(row=1, column=1, pady=5)

tk.Label(form_frame, text="Max Experience (years):", bg="#ffffff").grid(row=2, column=0, sticky="w")
max_experience_entry = tk.Entry(form_frame, width=40)
max_experience_entry.grid(row=2, column=1, pady=5)

# --- Skills Section ---
tk.Label(form_frame, text="Required Skills:", font=("Helvetica", 10, "bold"), bg="#ffffff").grid(row=3, column=0, sticky="w")
skills_frame = tk.Frame(form_frame, bg="#ffffff")
skills_frame.grid(row=3, column=1, sticky="w")
skill_entries = []
add_skill_box()
tk.Button(form_frame, text="+", command=add_skill_box, bg="#007acc", fg="white").grid(row=3, column=2)

# --- Tools Section ---
tk.Label(form_frame, text="Required Tools:", font=("Helvetica", 10, "bold"), bg="#ffffff").grid(row=4, column=0, sticky="w")
tools_frame = tk.Frame(form_frame, bg="#ffffff")
tools_frame.grid(row=4, column=1, sticky="w")
tool_entries = []
add_tool_box()
tk.Button(form_frame, text="+", command=add_tool_box, bg="#007acc", fg="white").grid(row=4, column=2)

# --- Degrees Section ---
tk.Label(form_frame, text="Required Degrees:", font=("Helvetica", 10, "bold"), bg="#ffffff").grid(row=5, column=0, sticky="w")
degrees_frame = tk.Frame(form_frame, bg="#ffffff")
degrees_frame.grid(row=5, column=1, sticky="w")
degree_entries = []
add_degree_box()
tk.Button(form_frame, text="+", command=add_degree_box, bg="#007acc", fg="white").grid(row=5, column=2)

# --- Buttons ---
tk.Button(form_frame, text="Add Designation", command=add_designation, bg="#28a745", fg="white", width=20).grid(row=6, columnspan=3, pady=10)

# --- Upload CV ---
tk.Button(root, text="Upload CV & Classify", command=classify_cv, bg="#17a2b8", fg="white", width=30).pack(pady=15)

# --- Output Result ---
result_output = tk.Label(root, text="", font=("Helvetica", 11), bg="#f4f4f4", wraplength=650, justify="left")
result_output.pack(pady=10)

# Load roles at start
load_roles()

root.mainloop()

