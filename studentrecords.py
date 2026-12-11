import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import csv
import os
from datetime import datetime


# ==========================================
# STUDENT RECORD MANAGEMENT SYSTEM
# ==========================================

DATABASE_FILE = "students.json"

students = []
selected_student_id = None


# ==========================================
# DATABASE
# ==========================================

def load_data():
    global students

    if os.path.exists(DATABASE_FILE):
        try:
            with open(DATABASE_FILE, "r") as file:
                students = json.load(file)
        except (json.JSONDecodeError, OSError):
            students = []
    else:
        students = []


def save_data():
    try:
        with open(DATABASE_FILE, "w") as file:
            json.dump(students, file, indent=4)
    except OSError:
        messagebox.showerror("Error", "Unable to save records.")


# ==========================================
# VALIDATION
# ==========================================

def validate_input():
    student_id = id_var.get().strip()
    name = name_var.get().strip()
    course = course_var.get()
    year = year_var.get()
    section = section_var.get()
    contact = contact_var.get().strip()
    email = email_var.get().strip()
    grade = grade_var.get().strip()
    attendance = attendance_var.get().strip()

    if not all([
        student_id, name, course, year, section,
        contact, email, grade, attendance
    ]):
        messagebox.showwarning(
            "Input Error",
            "Please complete all required fields."
        )
        return False

    if not student_id.isdigit():
        messagebox.showwarning(
            "Input Error",
            "Student ID must contain numbers only."
        )
        return False

    if not name.replace(" ", "").replace("-", "").isalpha():
        messagebox.showwarning(
            "Input Error",
            "Please enter a valid student name."
        )
        return False

    if not contact.isdigit() or len(contact) != 11:
        messagebox.showwarning(
            "Input Error",
            "Contact number must contain exactly 11 digits."
        )
        return False

    if "@" not in email or "." not in email.split("@")[-1]:
        messagebox.showwarning(
            "Input Error",
            "Please enter a valid email address."
        )
        return False

    try:
        grade_value = float(grade)
        attendance_value = float(attendance)

        if not 0 <= grade_value <= 100:
            raise ValueError

        if not 0 <= attendance_value <= 100:
            raise ValueError

    except ValueError:
        messagebox.showwarning(
            "Input Error",
            "Grade and attendance must be between 0 and 100."
        )
        return False

    return True


# ==========================================
# CLEAR FIELDS
# ==========================================

def clear_fields():
    global selected_student_id

    for variable in [
        id_var, name_var, course_var, year_var,
        section_var, contact_var, email_var,
        grade_var, attendance_var, search_var
    ]:
        variable.set("")

    selected_student_id = None
    id_entry.config(state="normal")

    for item in student_table.selection():
        student_table.selection_remove(item)


# ==========================================
# DISPLAY RECORDS
# ==========================================

def display_records(records=None):
    for item in student_table.get_children():
        student_table.delete(item)

    if records is None:
        records = students

    for student in records:
        student_table.insert(
            "",
            tk.END,
            values=(
                student["id"],
                student["name"],
                student["course"],
                student["year"],
                student["section"],
                student["contact"],
                student["email"],
                student["grade"],
                student["attendance"],
                student["status"]
            )
        )

    update_dashboard()


# ==========================================
# DASHBOARD
# ==========================================

def update_dashboard():
    total = len(students)

    passed = sum(
        1 for student in students
        if student["status"] == "PASSED"
    )

    failed = sum(
        1 for student in students
        if student["status"] == "FAILED"
    )

    average = 0

    if total > 0:
        average = sum(
            float(student["grade"])
            for student in students
        ) / total

    total_label.config(text=str(total))
    passed_label.config(text=str(passed))
    failed_label.config(text=str(failed))
    average_label.config(text=f"{average:.2f}")


# ==========================================
# ADD STUDENT
# ==========================================

def add_student():
    if not validate_input():
        return

    student_id = id_var.get().strip()

    for student in students:
        if student["id"] == student_id:
            messagebox.showwarning(
                "Duplicate Record",
                "Student ID already exists."
            )
            return

    grade = float(grade_var.get())
    attendance = float(attendance_var.get())

    student = {
        "id": student_id,
        "name": name_var.get().strip(),
        "course": course_var.get(),
        "year": year_var.get(),
        "section": section_var.get(),
        "contact": contact_var.get().strip(),
        "email": email_var.get().strip(),
        "grade": grade,
        "attendance": attendance,
        "status": "PASSED" if grade >= 75 else "FAILED",
        "date_added": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    students.append(student)

    save_data()
    display_records()
    clear_fields()

    messagebox.showinfo(
        "Success",
        "Student record added successfully."
    )


# ==========================================
# SELECT RECORD
# ==========================================

def select_record(event=None):
    global selected_student_id

    selected = student_table.selection()

    if not selected:
        return

    values = student_table.item(selected[0], "values")

    selected_student_id = values[0]

    id_var.set(values[0])
    name_var.set(values[1])
    course_var.set(values[2])
    year_var.set(values[3])
    section_var.set(values[4])
    contact_var.set(values[5])
    email_var.set(values[6])
    grade_var.set(values[7])
    attendance_var.set(values[8])

    id_entry.config(state="readonly")


# ==========================================
# UPDATE STUDENT
# ==========================================

def update_student():
    if selected_student_id is None:
        messagebox.showwarning(
            "Selection Error",
            "Please select a student record first."
        )
        return

    if not validate_input():
        return

    grade = float(grade_var.get())
    attendance = float(attendance_var.get())

    for student in students:
        if student["id"] == selected_student_id:

            student["name"] = name_var.get().strip()
            student["course"] = course_var.get()
            student["year"] = year_var.get()
            student["section"] = section_var.get()
            student["contact"] = contact_var.get().strip()
            student["email"] = email_var.get().strip()
            student["grade"] = grade
            student["attendance"] = attendance
            student["status"] = (
                "PASSED" if grade >= 75 else "FAILED"
            )

            save_data()
            display_records()
            clear_fields()

            messagebox.showinfo(
                "Success",
                "Student record updated successfully."
            )
            return


# ==========================================
# DELETE STUDENT
# ==========================================

def delete_student():
    global students

    selected = student_table.selection()

    if not selected:
        messagebox.showwarning(
            "Selection Error",
            "Please select a student to delete."
        )
        return

    student_id = student_table.item(
        selected[0], "values"
    )[0]

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this record?"
    )

    if confirm:
        students = [
            student for student in students
            if student["id"] != student_id
        ]

        save_data()
        display_records()
        clear_fields()

        messagebox.showinfo(
            "Success",
            "Student record deleted successfully."
        )


# ==========================================
# SEARCH STUDENT
# ==========================================

def search_student():
    keyword = search_var.get().strip().lower()

    if not keyword:
        messagebox.showwarning(
            "Search",
            "Please enter a name, ID, or course."
        )
        return

    results = [
        student for student in students
        if keyword in student["id"].lower()
        or keyword in student["name"].lower()
        or keyword in student["course"].lower()
        or keyword in student["section"].lower()
        or keyword in student["status"].lower()
    ]

    display_records(results)

    if not results:
        messagebox.showinfo(
            "Search",
            "No matching records found."
        )


# ==========================================
# FILTER RECORDS
# ==========================================

def filter_records():
    course = filter_course_var.get()
    status = filter_status_var.get()

    results = students

    if course != "All Courses":
        results = [
            s for s in results
            if s["course"] == course
        ]

    if status != "All Status":
        results = [
            s for s in results
            if s["status"] == status
        ]

    display_records(results)


# ==========================================
# SORT RECORDS
# ==========================================

def sort_records():
    option = sort_var.get()

    if option == "Name A-Z":
        students.sort(key=lambda s: s["name"].lower())

    elif option == "Name Z-A":
        students.sort(
            key=lambda s: s["name"].lower(),
            reverse=True
        )

    elif option == "Highest Grade":
        students.sort(
            key=lambda s: float(s["grade"]),
            reverse=True
        )

    elif option == "Lowest Grade":
        students.sort(
            key=lambda s: float(s["grade"])
        )

    elif option == "Highest Attendance":
        students.sort(
            key=lambda s: float(s["attendance"]),
            reverse=True
        )

    save_data()
    display_records()


# ==========================================
# VIEW STUDENT DETAILS
# ==========================================

def view_details():
    selected = student_table.selection()

    if not selected:
        messagebox.showwarning(
            "Selection Error",
            "Select a student record first."
        )
        return

    student_id = student_table.item(
        selected[0], "values"
    )[0]

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return

    details = tk.Toplevel(root)
    details.title("Student Details")
    details.geometry("400x480")
    details.configure(bg="white")
    details.resizable(False, False)

    tk.Label(
        details,
        text="STUDENT DETAILS",
        font=("Arial", 16, "bold"),
        bg="#34495E",
        fg="white",
        pady=15
    ).pack(fill="x")

    fields = [
        ("Student ID", student["id"]),
        ("Name", student["name"]),
        ("Course", student["course"]),
        ("Year Level", student["year"]),
        ("Section", student["section"]),
        ("Contact Number", student["contact"]),
        ("Email", student["email"]),
        ("Grade", student["grade"]),
        ("Attendance", f'{student["attendance"]}%'),
        ("Status", student["status"]),
        ("Date Added", student.get("date_added", "N/A"))
    ]

    for label, value in fields:
        tk.Label(
            details,
            text=f"{label}: {value}",
            font=("Arial", 10),
            bg="white",
            anchor="w",
            padx=20,
            pady=7
        ).pack(fill="x")

    tk.Button(
        details,
        text="Close",
        command=details.destroy,
        bg="#34495E",
        fg="white",
        width=15
    ).pack(pady=12)


# ==========================================
# ACADEMIC SUMMARY
# ==========================================

def academic_summary():
    if not students:
        messagebox.showinfo(
            "Academic Summary",
            "No student records available."
        )
        return

    top_student = max(
        students,
        key=lambda s: float(s["grade"])
    )

    average = sum(
        float(s["grade"]) for s in students
    ) / len(students)

    passed = sum(
        1 for s in students
        if s["status"] == "PASSED"
    )

    failed = len(students) - passed

    messagebox.showinfo(
        "Academic Summary",
        f"Total Students: {len(students)}\n"
        f"Class Average: {average:.2f}\n"
        f"Passed: {passed}\n"
        f"Failed: {failed}\n\n"
        f"Highest Grade:\n"
        f"{top_student['name']} - {top_student['grade']}"
    )


# ==========================================
# ATTENDANCE SUMMARY
# ==========================================

def attendance_summary():
    if not students:
        messagebox.showinfo(
            "Attendance Summary",
            "No student records available."
        )
        return

    average = sum(
        float(s["attendance"]) for s in students
    ) / len(students)

    low_attendance = [
        s for s in students
        if float(s["attendance"]) < 75
    ]

    names = "\n".join(
        f'{s["name"]} - {s["attendance"]}%'
        for s in low_attendance
    )

    if not names:
        names = "No students below 75% attendance."

    messagebox.showinfo(
        "Attendance Summary",
        f"Average Attendance: {average:.2f}%\n\n"
        f"Below 75% Attendance:\n{names}"
    )


# ==========================================
# EXPORT CSV
# ==========================================

def export_csv():
    if not students:
        messagebox.showwarning(
            "Export",
            "There are no records to export."
        )
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv")],
        initialfile="student_records.csv"
    )

    if not path:
        return

    try:
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=students[0].keys()
            )
            writer.writeheader()
            writer.writerows(students)

        messagebox.showinfo(
            "Export",
            "Records exported successfully."
        )

    except OSError as error:
        messagebox.showerror("Export Error", str(error))


# ==========================================
# IMPORT CSV
# ==========================================

def import_csv():
    path = filedialog.askopenfilename(
        filetypes=[("CSV Files", "*.csv")]
    )

    if not path:
        return

    required_fields = {
        "id", "name", "course", "year", "section",
        "contact", "email", "grade", "attendance", "status"
    }

    imported = 0

    try:
        with open(path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames or not required_fields.issubset(reader.fieldnames):
                messagebox.showerror(
                    "Import Error",
                    "The CSV file has an incorrect format."
                )
                return

            existing_ids = {
                student["id"] for student in students
            }

            for row in reader:
                if not row["id"].isdigit():
                    continue

                if row["id"] in existing_ids:
                    continue

                try:
                    grade = float(row["grade"])
                    attendance = float(row["attendance"])

                    if not 0 <= grade <= 100:
                        continue

                    if not 0 <= attendance <= 100:
                        continue

                except ValueError:
                    continue

                if not all(row[field].strip() for field in required_fields):
                    continue

                if row["status"] not in ["PASSED", "FAILED"]:
                    continue

                row["grade"] = grade
                row["attendance"] = attendance
                row.setdefault(
                    "date_added",
                    datetime.now().strftime("%Y-%m-%d %H:%M")
                )

                students.append(row)
                existing_ids.add(row["id"])
                imported += 1

        save_data()
        display_records()

        messagebox.showinfo(
            "Import Complete",
            f"{imported} records imported successfully."
        )

    except (OSError, csv.Error) as error:
        messagebox.showerror("Import Error", str(error))


# ==========================================
# MAIN WINDOW
# ==========================================

root = tk.Tk()
root.title("Student Record Management System")
root.geometry("1350x790")
root.minsize(1100, 650)
root.configure(bg="#F3F4F6")


# ==========================================
# TKINTER VARIABLES
# ==========================================

id_var = tk.StringVar()
name_var = tk.StringVar()
course_var = tk.StringVar()
year_var = tk.StringVar()
section_var = tk.StringVar()
contact_var = tk.StringVar()
email_var = tk.StringVar()
grade_var = tk.StringVar()
attendance_var = tk.StringVar()

search_var = tk.StringVar()
filter_course_var = tk.StringVar(value="All Courses")
filter_status_var = tk.StringVar(value="All Status")
sort_var = tk.StringVar(value="Name A-Z")


# ==========================================
# STYLE
# ==========================================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="#333333",
    fieldbackground="white",
    rowheight=28,
    font=("Arial", 9)
)

style.configure(
    "Treeview.Heading",
    background="#E5E7EB",
    foreground="#222222",
    font=("Arial", 9, "bold")
)

style.map(
    "Treeview",
    background=[("selected", "#D1DCEB")],
    foreground=[("selected", "#222222")]
)


# ==========================================
# HEADER
# ==========================================

header = tk.Frame(root, bg="#34495E", height=65)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="Student Record Management System",
    font=("Arial", 19, "bold"),
    bg="#34495E",
    fg="white"
).pack(side="left", padx=25, pady=15)


# ==========================================
# DASHBOARD
# ==========================================

dashboard = tk.Frame(root, bg="#F3F4F6")
dashboard.pack(fill="x", padx=20, pady=15)


def dashboard_card(parent, title):
    frame = tk.Frame(
        parent,
        bg="white",
        highlightbackground="#D1D5DB",
        highlightthickness=1
    )

    tk.Label(
        frame,
        text=title,
        font=("Arial", 9),
        bg="white",
        fg="#6B7280"
    ).pack(pady=(12, 3))

    value = tk.Label(
        frame,
        text="0",
        font=("Arial", 19, "bold"),
        bg="white",
        fg="#34495E"
    )
    value.pack(pady=(0, 12))

    return frame, value


cards = [
    dashboard_card(dashboard, "TOTAL STUDENTS"),
    dashboard_card(dashboard, "PASSED"),
    dashboard_card(dashboard, "FAILED"),
    dashboard_card(dashboard, "CLASS AVERAGE")
]

for index, (frame, value) in enumerate(cards):
    frame.grid(row=0, column=index, padx=6, sticky="ew")
    dashboard.grid_columnconfigure(index, weight=1)

total_label = cards[0][1]
passed_label = cards[1][1]
failed_label = cards[2][1]
average_label = cards[3][1]


# ==========================================
# STUDENT INFORMATION
# ==========================================

form_frame = tk.LabelFrame(
    root,
    text=" Student Information ",
    font=("Arial", 10, "bold"),
    bg="white",
    fg="#34495E",
    padx=15,
    pady=12
)

form_frame.pack(fill="x", padx=20, pady=5)


def add_input(label, variable, row, column, options=None):
    tk.Label(
        form_frame,
        text=label,
        font=("Arial", 9),
        bg="white",
        fg="#333333"
    ).grid(
        row=row,
        column=column,
        sticky="w",
        padx=8,
        pady=8
    )

    if options:
        widget = ttk.Combobox(
            form_frame,
            textvariable=variable,
            values=options,
            state="readonly",
            width=23
        )
    else:
        widget = tk.Entry(
            form_frame,
            textvariable=variable,
            width=26,
            font=("Arial", 9),
            relief="solid",
            bd=1
        )

    widget.grid(
        row=row,
        column=column + 1,
        sticky="ew",
        padx=8,
        pady=8
    )

    return widget


id_entry = add_input("Student ID:", id_var, 0, 0)
add_input("Student Name:", name_var, 0, 2)

add_input(
    "Course:",
    course_var,
    0,
    4,
    ["BSIT", "BSCS", "BSIS", "BSCpE", "BSA", "BSBA"]
)

add_input(
    "Year Level:",
    year_var,
    1,
    0,
    ["1st Year", "2nd Year", "3rd Year", "4th Year"]
)

add_input(
    "Section:",
    section_var,
    1,
    2,
    ["A", "B", "C", "D", "E"]
)

add_input("Contact Number:", contact_var, 1, 4)
add_input("Email Address:", email_var, 2, 0)
add_input("Grade:", grade_var, 2, 2)
add_input("Attendance (%):", attendance_var, 2, 4)


# ==========================================
# BUTTONS
# ==========================================

button_frame = tk.Frame(root, bg="#F3F4F6")
button_frame.pack(pady=10)


def make_button(parent, text, command, color="#34495E", width=13):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        font=("Arial", 9, "bold"),
        width=width,
        height=2,
        relief="flat",
        cursor="hand2"
    )


buttons = [
    ("ADD RECORD", add_student, "#34495E"),
    ("UPDATE", update_student, "#34495E"),
    ("DELETE", delete_student, "#A94442"),
    ("CLEAR", clear_fields, "#6B7280"),
    ("VIEW DETAILS", view_details, "#34495E")
]

for index, (text, command, color) in enumerate(buttons):
    make_button(
        button_frame,
        text,
        command,
        color
    ).grid(row=0, column=index, padx=5)


# ==========================================
# SEARCH AND FILTER
# ==========================================

search_frame = tk.Frame(root, bg="white", padx=12, pady=12)
search_frame.pack(fill="x", padx=20, pady=5)

tk.Label(
    search_frame,
    text="Search:",
    bg="white",
    font=("Arial", 9, "bold")
).pack(side="left", padx=5)

tk.Entry(
    search_frame,
    textvariable=search_var,
    width=22,
    font=("Arial", 9)
).pack(side="left", padx=5)

make_button(
    search_frame,
    "SEARCH",
    search_student,
    width=10
).pack(side="left", padx=3)

make_button(
    search_frame,
    "SHOW ALL",
    lambda: display_records(),
    "#6B7280",
    10
).pack(side="left", padx=3)

tk.Label(
    search_frame,
    text="Course:",
    bg="white"
).pack(side="left", padx=5)

ttk.Combobox(
    search_frame,
    textvariable=filter_course_var,
    values=[
        "All Courses", "BSIT", "BSCS", "BSIS",
        "BSCpE", "BSA", "BSBA"
    ],
    state="readonly",
    width=12
).pack(side="left", padx=3)

tk.Label(
    search_frame,
    text="Status:",
    bg="white"
).pack(side="left", padx=5)

ttk.Combobox(
    search_frame,
    textvariable=filter_status_var,
    values=["All Status", "PASSED", "FAILED"],
    state="readonly",
    width=12
).pack(side="left", padx=3)

make_button(
    search_frame,
    "FILTER",
    filter_records,
    width=9
).pack(side="left", padx=3)

tk.Label(
    search_frame,
    text="Sort:",
    bg="white"
).pack(side="left", padx=5)

ttk.Combobox(
    search_frame,
    textvariable=sort_var,
    values=[
        "Name A-Z",
        "Name Z-A",
        "Highest Grade",
        "Lowest Grade",
        "Highest Attendance"
    ],
    state="readonly",
    width=17
).pack(side="left", padx=3)

make_button(
    search_frame,
    "SORT",
    sort_records,
    width=8
).pack(side="left", padx=3)


# ==========================================
# RECORD TABLE
# ==========================================

table_frame = tk.LabelFrame(
    root,
    text=" Student Records ",
    font=("Arial", 10, "bold"),
    bg="white",
    fg="#34495E",
    padx=10,
    pady=10
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

columns = (
    "ID", "NAME", "COURSE", "YEAR", "SECTION",
    "CONTACT", "EMAIL", "GRADE", "ATTENDANCE", "STATUS"
)

student_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=8
)

widths = {
    "ID": 65,
    "NAME": 140,
    "COURSE": 75,
    "YEAR": 75,
    "SECTION": 65,
    "CONTACT": 110,
    "EMAIL": 170,
    "GRADE": 65,
    "ATTENDANCE": 95,
    "STATUS": 80
}

for column in columns:
    student_table.heading(column, text=column)
    student_table.column(
        column,
        width=widths[column],
        anchor="center"
    )

vertical_scroll = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=student_table.yview
)

horizontal_scroll = ttk.Scrollbar(
    table_frame,
    orient="horizontal",
    command=student_table.xview
)

student_table.configure(
    yscrollcommand=vertical_scroll.set,
    xscrollcommand=horizontal_scroll.set
)

student_table.grid(row=0, column=0, sticky="nsew")
vertical_scroll.grid(row=0, column=1, sticky="ns")
horizontal_scroll.grid(row=1, column=0, sticky="ew")

table_frame.grid_rowconfigure(0, weight=1)
table_frame.grid_columnconfigure(0, weight=1)

student_table.bind(
    "<<TreeviewSelect>>",
    select_record
)


# ==========================================
# REPORTS AND DATA MANAGEMENT
# ==========================================

report_frame = tk.Frame(root, bg="#F3F4F6")
report_frame.pack(pady=5)

make_button(
    report_frame,
    "ACADEMIC SUMMARY",
    academic_summary,
    width=17
).pack(side="left", padx=5)

make_button(
    report_frame,
    "ATTENDANCE SUMMARY",
    attendance_summary,
    width=18
).pack(side="left", padx=5)

make_button(
    report_frame,
    "EXPORT CSV",
    export_csv,
    "#3B7554",
    13
).pack(side="left", padx=5)

make_button(
    report_frame,
    "IMPORT CSV",
    import_csv,
    "#3B7554",
    13
).pack(side="left", padx=5)


# ==========================================
# KEYBOARD SHORTCUTS
# ==========================================

root.bind("<Control-n>", lambda event: clear_fields())
root.bind("<Control-f>", lambda event: search_student())
root.bind("<Escape>", lambda event: clear_fields())


# ==========================================
# EXIT APPLICATION
# ==========================================

def close_application():
    confirm = messagebox.askyesno(
        "Exit",
        "Are you sure you want to close the application?"
    )

    if confirm:
        save_data()
        root.destroy()


root.protocol("WM_DELETE_WINDOW", close_application)


# ==========================================
# START APPLICATION
# ==========================================

load_data()
display_records()

root.mainloop()
