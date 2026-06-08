import os
import tkinter as tk
from tkinter import Toplevel, messagebox, ttk
from tkinter import StringVar
from PIL import Image, ImageTk
import qrcode
import sqlite3
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

class Qr_Generator:
    def __init__(self, root):
        self.root = root
        self.root.geometry("900x600+100+50")  
        self.root.title("QR Generator")
        self.dark_mode = False
        
        # Light and dark mode colors
        self.light_bg, self.light_fg, self.light_button_bg, self.light_button_fg, self.light_header_bg, self.light_header_fg = "#FFFFFF", "black", "#2196f3", "white", "#053246", "white"
        self.dark_bg, self.dark_fg, self.dark_button_bg, self.dark_button_fg, self.dark_header_bg, self.dark_header_fg = "#2E2E2E", "white", "#607D8B", "white", "#1A1A1A", "white"
        
        # Title Label
        self.title = tk.Label(self.root, text="QR Code Generator", font=("times new roman", 40), bg=self.light_header_bg, fg=self.light_header_fg, anchor='w')
        self.title.place(x=0, y=0, relwidth=1)

        # Student Details Frame
        self.var_stu_id, self.var_stu_name, self.var_stu_department, self.var_stu_college = StringVar(), StringVar(), StringVar(), StringVar()
        self.student_Frame = tk.Frame(self.root, bd=2, relief=tk.RIDGE, bg=self.light_bg)
        self.student_Frame.place(x=50, y=100, width=500, height=400)
        
        student_title = tk.Label(self.student_Frame, text="Student Details", font=("goudy old style", 20), bg=self.light_header_bg, fg=self.light_header_fg)
        student_title.place(x=0, y=0, relwidth=1)
        
        labels = ["Student ID", "Name", "Department", "College"]
        positions = [(20, 60), (20, 100), (20, 140), (20, 180)]
        entries = [self.var_stu_id, self.var_stu_name, self.var_stu_department, self.var_stu_college]
        
        for i in range(4):
            tk.Label(self.student_Frame, text=labels[i], font=("times new roman", 15, "bold"), bg=self.light_bg).place(x=positions[i][0], y=positions[i][1])
            tk.Entry(self.student_Frame, font=("times new roman", 15), textvariable=entries[i], bg="lightyellow").place(x=200, y=positions[i][1])

        # Buttons
        tk.Button(self.student_Frame, text="QR Generate", command=self.generate, font=("times new roman", 18, 'bold'), bg=self.light_button_bg, fg=self.light_button_fg).place(x=90, y=230, width=180, height=30)
        tk.Button(self.student_Frame, text="Generate PDF", command=self.generate_pdf, font=("times new roman", 18, 'bold'), bg=self.light_button_bg, fg=self.light_button_fg).place(x=165, y=265, width=180, height=30)
        tk.Button(self.student_Frame, text="Clear", command=self.clear, font=("times new roman", 18, 'bold'), bg=self.light_button_bg, fg=self.light_button_fg).place(x=282, y=230, width=120, height=30)

        # Message label
        self.msg = ""
        self.lbl_msg = tk.Label(self.student_Frame, text=self.msg, font=("times new roman", 20), bg=self.light_bg, fg=self.light_fg)
        self.lbl_msg.place(x=0, y=310, relwidth=1)

        # QR Code Frame
        self.qr_Frame = tk.Frame(self.root, bd=2, relief=tk.RIDGE, bg=self.light_bg)
        self.qr_Frame.place(x=600, y=100, width=250, height=400)
        
        student_title = tk.Label(self.qr_Frame, text="Student QR Code", font=("goudy old style", 20), bg=self.light_header_bg, fg=self.light_header_fg)
        student_title.place(x=0, y=0, relwidth=1)
        
        self.qr_code = tk.Label(self.qr_Frame, text="No QR\n Available", font=("times new roman", 15), bg="#3f51b5", fg="white", bd=1, relief=tk.RIDGE)
        self.qr_code.place(x=35, y=100, width=180, height=180)

        # Aligning buttons to the right side of QR Code Frame
        button_x_pos = 600 + 250 - 180  # Aligning the buttons to the right edge of the QR Code frame
        
        self.btn_view_history = tk.Button(self.root, text="View History", command=self.view_history, font=("times new roman", 18, 'bold'), bg="#2196f3", fg="white")
        self.btn_view_history.place(x=650, y=410, width=150, height=30)

        self.btn_clear_history = tk.Button(self.root, text="Clear History", command=self.clear_history, font=("times new roman", 18, 'bold'), bg="#f44336", fg="white")
        self.btn_clear_history.place(x=650, y=445, width=150, height=30)

        self.btn_toggle_mode = tk.Button(self.root, text="Mode", command=self.toggle_mode, font=("times new roman", 18, 'bold'), bg=self.light_button_bg, fg=self.light_button_fg)
        self.btn_toggle_mode.place(x=730, y=500, width=120, height=30)

        # Help Button
        self.btn_help = tk.Button(self.root, text="Help", command=self.show_help, font=("times new roman", 18, 'bold'), bg="#4CAF50", fg="white")
        self.btn_help.place(x=600, y=500, width=120, height=30)  # Positioned beside the "Mode" button
        
        # Database Initialization
        self.create_db()

    def create_db(self):
        # Create a SQLite database to store student details and QR codes
        conn = sqlite3.connect("student_qr.db")
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS students (
                            id TEXT PRIMARY KEY, 
                            name TEXT, 
                            department TEXT, 
                            college TEXT, 
                            qr_code_path TEXT)''')
        conn.commit()
        conn.close()

    def clear(self):
        self.var_stu_id.set("")
        self.var_stu_name.set("")
        self.var_stu_department.set("")
        self.var_stu_college.set("")
        self.msg = ''
        self.lbl_msg.config(text=self.msg)
        self.qr_code.config(image='')

    def generate(self):
        if self.var_stu_college.get() == '' or self.var_stu_department.get() == '' or self.var_stu_id.get() == '' or self.var_stu_name.get() == '':
            self.msg = 'All Fields are Required!!!'
            self.lbl_msg.config(text=self.msg, fg='red')
        else:
            qr_data = (f"Student ID:{self.var_stu_id.get()}\nName:{self.var_stu_name.get()}\n Department:{self.var_stu_department.get()}\nCollege:{self.var_stu_college.get()} ")
            qr_code = qrcode.make(qr_data)

            # Ensure QRcode directory exists
            if not os.path.exists('QRcode'):
                os.makedirs('QRcode')

            # Save the QR code to file
            qr_code_path = f"QRcode/stu_{self.var_stu_id.get()}.png"
            qr_code.save(qr_code_path)

            # Save student details and QR code path in database
            self.save_student_details(qr_code_path)

            # Open the saved QR code image with PIL for resizing
            qr_image = Image.open(qr_code_path)
            qr_image = qr_image.resize((180, 180))
            self.im = ImageTk.PhotoImage(qr_image)
            self.qr_code.config(image=self.im)

            self.msg = "QR Generated Successfully!!!"
            self.lbl_msg.config(text=self.msg, fg='green')

    def save_student_details(self, qr_code_path):
        # Save student details to the database
        conn = sqlite3.connect("student_qr.db")
        cursor = conn.cursor()
        cursor.execute('''INSERT OR REPLACE INTO students (id, name, department, college, qr_code_path) 
                          VALUES (?, ?, ?, ?, ?)''', 
                       (self.var_stu_id.get(), self.var_stu_name.get(), self.var_stu_department.get(), self.var_stu_college.get(), qr_code_path))
        conn.commit()
        conn.close()

    def generate_pdf(self):
        if self.var_stu_college.get() == '' or self.var_stu_department.get() == '' or self.var_stu_id.get() == '' or self.var_stu_name.get() == '':
            self.msg = 'All Fields are Required to generate PDF!!!'
            self.lbl_msg.config(text=self.msg, fg='red')
        else:
            pdf_file = f"Student_Report_{self.var_stu_id.get()}.pdf"
            c = canvas.Canvas(pdf_file, pagesize=letter)
            c.setFont("Helvetica", 12)
            y_position = 750

            # Draw text for each field
            c.drawString(100, y_position, f"Student ID: {self.var_stu_id.get()}")
            y_position -= 20
            c.drawString(100, y_position, f"Name: {self.var_stu_name.get()}")
            y_position -= 20
            c.drawString(100, y_position, f"Department: {self.var_stu_department.get()}")
            y_position -= 20
            c.drawString(100, y_position, f"College: {self.var_stu_college.get()}")
            y_position -= 20  # Additional space before QR code

            # Add QR code image to PDF
            qr_code_image = f"QRcode/stu_{self.var_stu_id.get()}.png"
            c.drawImage(qr_code_image, 100, y_position - 180, width=180, height=180)

            c.save()

            self.msg = f"PDF Report Generated Successfully: \n{pdf_file}"
            self.lbl_msg.config(text=self.msg, fg='green')

    def show_help(self):
        # Show help message in a new window
        help_window = Toplevel(self.root)
        help_window.geometry("600x200+300+250")
        help_window.title("Help - QR Generator")

        help_text = (
            "This is a QR Code Generator for student details.\n\n"
            "Steps to use:\n"
            "1. Enter student details in the form.\n"
            "2. Click 'QR Generate' to create the student's QR code.\n"
            "3. Click 'Generate PDF' to generate a PDF report with student details and QR code.\n"
            "4. Click 'Clear' to reset the fields.\n"
            "5. Click 'View History' to see previously generated QR codes."
        )
        
        tk.Label(help_window, text=help_text, font=("Arial", 10), justify=tk.LEFT).pack(padx=20, pady=20)

    def view_history(self):
        history_window = Toplevel(self.root)
        history_window.geometry("800x500+200+100")
        history_window.title("History of QR Codes")
        
        tree = ttk.Treeview(history_window, columns=("ID", "Name", "Department", "College"), show="headings")
        tree.pack(fill=tk.BOTH, expand=True)

        tree.heading("ID", text="Student ID")
        tree.heading("Name", text="Name")
        tree.heading("Department", text="Department")
        tree.heading("College", text="College")

        tree.column("ID", width=150)
        tree.column("Name", width=200)
        tree.column("Department", width=150)
        tree.column("College", width=150)

        student_records = self.get_saved_student_data()

        for record in student_records:
            tree.insert("", "end", values=record)

        def show_qr(event):
            selected_item = tree.selection()[0]
            student_id = tree.item(selected_item)["values"][0]
            self.show_qr_code(student_id)

        tree.bind("<Double-1>", show_qr)

    def get_saved_student_data(self):
        conn = sqlite3.connect("student_qr.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students")
        records = cursor.fetchall()
        conn.close()
        return records

    def show_qr_code(self, student_id):
        qr_code_file = f"QRcode/stu_{student_id}.png"
        
        if os.path.exists(qr_code_file):
            qr_image = Image.open(qr_code_file)
            qr_image = qr_image.resize((300, 300))
            qr_image = ImageTk.PhotoImage(qr_image)

            qr_window = Toplevel(self.root)
            qr_window.title(f"QR Code for Student ID {student_id}")
            qr_label = tk.Label(qr_window, image=qr_image)
            qr_label.image = qr_image
            qr_label.pack(padx=20, pady=20)
        else:
            messagebox.showerror("Error", "QR code not found for this student.")
            
    def clear_history(self):
        conn = sqlite3.connect("student_qr.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students")
        conn.commit()
        conn.close()
        self.msg = "History cleared successfully!"
        self.lbl_msg.config(text=self.msg, fg='green')

    def toggle_mode(self):
        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            self.apply_dark_mode()
        else:
            self.apply_light_mode()

    def apply_dark_mode(self):
        self.root.config(bg=self.dark_bg)
        self.title.config(bg=self.dark_header_bg, fg=self.dark_header_fg)
        self.student_Frame.config(bg=self.dark_bg)
        self.qr_Frame.config(bg=self.dark_bg)
        self.btn_view_history.config(bg=self.dark_button_bg, fg=self.dark_button_fg)
        self.btn_clear_history.config(bg=self.dark_button_bg, fg=self.dark_button_fg)
        self.btn_toggle_mode.config(bg=self.dark_button_bg, fg=self.dark_button_fg)
        self.lbl_msg.config(bg=self.dark_bg, fg=self.dark_fg)

    def apply_light_mode(self):
        self.root.config(bg=self.light_bg)
        self.title.config(bg=self.light_header_bg, fg=self.light_header_fg)
        self.student_Frame.config(bg=self.light_bg)
        self.qr_Frame.config(bg=self.light_bg)
        self.btn_view_history.config(bg=self.light_button_bg, fg=self.light_button_fg)
        self.btn_clear_history.config(bg=self.light_button_bg, fg=self.light_button_fg)
        self.btn_toggle_mode.config(bg=self.light_button_bg, fg=self.light_button_fg)
        self.lbl_msg.config(bg=self.light_bg, fg=self.light_fg)


# Create root window and start Tkinter loop
root = tk.Tk()
obj = Qr_Generator(root)
root.mainloop()
