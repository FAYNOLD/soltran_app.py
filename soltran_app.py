
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import mysql.connector
from datetime import datetime, date
from tkcalendar import Calendar
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, send_from_directory
import threading
import os
from functools import wraps
from contextlib import closing
from dotenv import load_dotenv
import re
import time
import subprocess
import sys
import webbrowser
from PIL import Image, ImageTk
import io
import base64
import shutil
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
# system_tray_notification.py
import tkinter as tk
from tkinter import ttk
import threading
import time


# ======================
# Notification System
# ======================

import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import platform
import subprocess

load_dotenv()

class NotificationSystem:
    def __init__(self):
        self.email_enabled = True
        self.setup_email_config()
    
    def setup_email_config(self):
        """Setup email configuration from environment variables"""
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_username = os.getenv('SMTP_USERNAME', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', 'xdlz jorr afkc aqryss')
        self.from_email = os.getenv('FROM_EMAIL', 'noreply@solomontransit.com')
        
        # Check if email configuration is complete
        if not all([self.smtp_username, self.smtp_password]):
            self.email_enabled = False
            print("Email notifications disabled - missing SMTP configuration")
    
    def send_booking_confirmation_email(self, user_email, user_name, booking_details):
        """Send booking confirmation email to user"""
        if not self.email_enabled:
            print("Email notifications are disabled")
            return False
        
        try:
            subject = f"Booking Confirmation - #{booking_details['booking_id']}"
            
            # Simple text email (avoid HTML for simplicity)
            text_content = f"""
            Solomon Transit - Booking Confirmation
            
            Dear {user_name},
            
            Your booking has been confirmed!
            
            Booking Details:
            - Booking ID: #{booking_details['booking_id']}
            - Room: {booking_details['room_number']} - {booking_details['room_type']}
            - Check-in: {booking_details['check_in']}
            - Check-out: {booking_details['check_out']}
            - Total Amount: ${booking_details['total_amount']:.2f}
            
            Important Information:
            - Please bring valid ID during check-in
            - Check-in time: 2:00 PM
            - Check-out time: 11:00 AM
            
            Thank you for choosing Solomon Transit!
            """
            
            # Create message
            msg = MIMEMultipart()
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = user_email
            
            # Attach text version
            msg.attach(MIMEText(text_content, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            print(f"Booking confirmation email sent to {user_email}")
            return True
            
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False

    def show_desktop_notification(self, title, message, root_window=None):
        """Show desktop notification using system tray"""
        try:
            # Use the system tray notification if available
            if root_window and hasattr(root_window, 'system_tray'):
                root_window.system_tray.show_notification(title, message)
            else:
                # Fallback: show a simple messagebox
                import tkinter.messagebox as messagebox
                messagebox.showinfo(title, message)
        except Exception as e:
            print(f"Desktop notification error: {e}")

class SystemTrayNotification:
    def __init__(self, root):
        self.root = root
        self.notification_window = None
        
    def show_notification(self, title, message, duration=5000):
        """Show a system tray-like notification"""
        def create_notification():
            try:
                # Create notification window
                self.notification_window = tk.Toplevel(self.root)
                self.notification_window.overrideredirect(True)
                self.notification_window.attributes('-topmost', True)
                self.notification_window.configure(bg='#2a2a4a', bd=1, relief='solid')
                
                # Position at bottom-right
                screen_width = self.root.winfo_screenwidth()
                screen_height = self.root.winfo_screenheight()
                window_width = 300
                window_height = 100
                
                x = screen_width - window_width - 20
                y = screen_height - window_height - 50
                
                self.notification_window.geometry(f'{window_width}x{window_height}+{x}+{y}')
                
                # Content
                title_label = tk.Label(self.notification_window, text=title, 
                                     fg='#8a2be2', bg='#2a2a4a', font=('Helvetica', 11, 'bold'))
                title_label.pack(pady=(10, 5))
                
                message_label = tk.Label(self.notification_window, text=message, 
                                       fg='white', bg='#2a2a4a', font=('Helvetica', 9),
                                       wraplength=280)
                message_label.pack(pady=5)
                
                # Close button
                close_btn = tk.Button(self.notification_window, text='×', 
                                    command=self.notification_window.destroy,
                                    bg='#8a2be2', fg='white', font=('Helvetica', 10),
                                    bd=0, width=3)
                close_btn.place(x=window_width-30, y=5)
                
                # Auto-close
                self.notification_window.after(duration, self.notification_window.destroy)
            except Exception as e:
                print(f"Notification error: {e}")
        
        try:
            self.root.after(0, create_notification)
        except Exception as e:
            print(f"Notification scheduling error: {e}")

# Global instances
notification_system = NotificationSystem()




# Modern color scheme - Updated with dark theme and neon purple
COLORS = {
    "primary": "#1a1a2e",  # Dark blue
    "secondary": "#16213e",  # Darker blue
    "accent": "#8a2be2",  # Neon purple
    "light": "#ecf0f1",
    "dark": "#27548c",  # Dark blue
    "success": "#00ff99",  # Neon green
    "danger": "#ff4d4d",  # Bright red
    "warning": "#ffcc00",  # Yellow
    "text": "#ffffff",  # White text for dark background
    "text_secondary": "#cccccc",  # Light gray text
    "card_bg": "#3A3A61",  # Card background
    "input_bg": "#2a2a4a"  # Input field background
}

DEFAULT_ADMIN_USER = {
    'user_id': 0,
    'name': 'Admin',
    'email': 'admin@solomon.com',
    'is_admin': True
}

# ======================
# Database Configuration
# ======================

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', 'FAYN200267'),
        database=os.getenv('DB_NAME', 'solomon_transit')
    )

def initialize_database():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        # Rooms table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_id INT AUTO_INCREMENT PRIMARY KEY,
            room_number VARCHAR(4) NOT NULL,
            room_type VARCHAR(45) NOT NULL,
            capacity INT,
            price DECIMAL(10,2),
            monthly_rate DECIMAL(10,2),  -- ADD THIS LINE
            status ENUM('available', 'occupied', 'maintenance') DEFAULT 'available',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """)
        
        # Users table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(45) NOT NULL,
            email VARCHAR(45) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            phone VARCHAR(45),
            is_admin BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """)

        # Bookings table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT,
            room_id INT,
            check_in DATE NOT NULL,
            check_out DATE NOT NULL,
            booking_type ENUM('daily', 'monthly') DEFAULT 'daily',
            status ENUM('confirmed', 'cancelled') DEFAULT 'confirmed',
            payment_status ENUM('pending', 'paid', 'refunded') DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (room_id) REFERENCES rooms(room_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
        """)
        
        # Payments table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INT AUTO_INCREMENT PRIMARY KEY,
            booking_id INT,
            amount DECIMAL(10,2) NOT NULL,
            method VARCHAR(45),
            transaction_id VARCHAR(45),
            status ENUM('success', 'failed', 'pending') DEFAULT 'pending',
            receipt_filename VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
        )
        """)
        
        
        # Insert sample data if tables are empty
        cursor.execute("SELECT COUNT(*) AS count FROM rooms")
        if cursor.fetchone()['count'] == 0:
            sample_rooms = [
                ('101', 'Shared Room', 2, 25.00, 300.00),
                ('102', 'Shared Room', 2, 25.00, 300.00),
                ('201', 'Self-Contained Unit', 4, 50.00, 400.00),
                ('202', 'Self-Contained Unit', 4, 50.00, 400.00),
                ('301', 'Single Room', 1, 35.00, 250.00),
                ('302', 'Single Room', 1, 35.00, 250.00),
            ]
            cursor.executemany("""
            INSERT INTO rooms (room_number, room_type, capacity, price, monthly_rate)
            VALUES (%s, %s, %s, %s)
            """, sample_rooms)
        
        # Add admin user if none exists
        cursor.execute("SELECT COUNT(*) AS count FROM users WHERE is_admin = TRUE")
        admin_count = cursor.fetchone()['count']
        print(f"Admin users found: {admin_count}")  # Debug
        
        if admin_count == 0:
            admin_password = os.getenv('ADMIN_PASSWORD', 'admin123')
            print(f"Creating admin with password: {admin_password}")  # Debug
            
            hashed_password = generate_password_hash(admin_password)
            print(f"Hashed password: {hashed_password}")  # Debug
            
            cursor.execute("""
            INSERT INTO users (name, email, password, phone, is_admin)
            VALUES (%s, %s, %s, %s, TRUE)
            """, ("Admin", os.getenv('ADMIN_EMAIL', 'admin@solomon.com'), hashed_password, "1234567890"))
            
            print("Admin user created successfully")  # Debug
        
        conn.commit()
    except Exception as e:
        print(f"Database initialization error: {e}")  # Debug
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

# ======================
# GUI Application
# ======================

class ModernLoginWindow:
    def __init__(self, root, on_login_success):
        self.root = root
        self.root.title("Solomon Transit - Login")
        self.root.state('zoomed')
        self.root.configure(bg=COLORS["primary"])
        self.on_login_success = on_login_success
        
        # Allow window to be resizable
        self.root.resizable(True, True)
            
        # Custom fonts
        self.title_font = ("Helvetica", 28, "bold")
        self.subtitle_font = ("Helvetica", 12)
        self.button_font = ("Helvetica", 14, "bold")
        
        # Create a canvas for background image
        self.canvas = tk.Canvas(self.root, bg=COLORS["primary"], highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Load and set background image
        self.setup_background()
        
        # Create login container
        self.login_container = tk.Frame(self.root, bg=COLORS["card_bg"], relief=tk.RAISED, bd=0)
        self.login_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=400, height=500)
        
        # Add decorative elements
        self.add_decorative_elements()
        
        # Logo/Title
        title_frame = tk.Frame(self.login_container, bg=COLORS["card_bg"])
        title_frame.pack(pady=(30, 20))
        
        tk.Label(title_frame, text="SOLOMON TRANSIT", font=self.title_font, 
                fg=COLORS["accent"], bg=COLORS["card_bg"]).pack()
        tk.Label(title_frame, text="Premium Student Accommodations", font=("Helvetica", 10), 
                fg=COLORS["text_secondary"], bg=COLORS["card_bg"]).pack(pady=(5, 0))
        
        # Form container
        form_container = tk.Frame(self.login_container, bg=COLORS["card_bg"])
        form_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Email field
        email_frame = tk.Frame(form_container, bg=COLORS["card_bg"])
        email_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(email_frame, text="Email", font=self.subtitle_font, 
                fg=COLORS["text_secondary"], bg=COLORS["card_bg"], anchor='w').pack(fill=tk.X)
        
        self.email_entry = ttk.Entry(email_frame, font=self.subtitle_font)
        self.email_entry.pack(fill=tk.X, pady=(5, 0), ipady=8)
        
        # Password field
        password_frame = tk.Frame(form_container, bg=COLORS["card_bg"])
        password_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(password_frame, text="Password", font=self.subtitle_font, 
                fg=COLORS["text_secondary"], bg=COLORS["card_bg"], anchor='w').pack(fill=tk.X)
        
        self.password_entry = ttk.Entry(password_frame, font=self.subtitle_font, show="•")
        self.password_entry.pack(fill=tk.X, pady=(5, 0), ipady=8)
        
        # Remember me checkbox
        remember_frame = tk.Frame(form_container, bg=COLORS["card_bg"])
        remember_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.remember_var = tk.BooleanVar()
        ttk.Checkbutton(remember_frame, text="Remember me", variable=self.remember_var,
                       style='Dark.TCheckbutton').pack(anchor='w')
        
        # Login button
        login_btn = tk.Button(form_container, text="LOGIN", font=self.button_font,
                             bg=COLORS["accent"], fg="white", bd=0, padx=30, pady=12,
                             command=self.attempt_login, cursor="hand2",
                             activebackground="#6a1cb9", activeforeground="white")
        login_btn.pack(fill=tk.X, pady=(10, 5))
        
        
        # Status label
        self.status_label = tk.Label(form_container, text="", font=("Helvetica", 10),
                                   fg=COLORS["danger"], bg=COLORS["card_bg"], height=2)
        self.status_label.pack(fill=tk.X, pady=(10, 0))
        
        # Configure styles
        self.configure_styles()
        
        # Database connection
        self.db_connection = get_db_connection()
        self.cursor = self.db_connection.cursor(dictionary=True)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.attempt_login())
        
        # Add focus effects
        self.setup_focus_effects()
    
    def setup_background(self):
        try:
            # Try to load a background image
            # You can replace this with your own image path
            bg_image_path = "background.jpg"  # Default path
            
            # Create a default background image if none exists
            if not os.path.exists(bg_image_path):
                # Create a simple gradient background programmatically
                width = self.root.winfo_screenwidth()
                height = self.root.winfo_screenheight()
                
                # Create gradient from primary to secondary color
                for i in range(height):
                    r = int(int(COLORS["primary"][1:3], 16) * (1 - i/height) + int(COLORS["secondary"][1:3], 16) * (i/height))
                    g = int(int(COLORS["primary"][3:5], 16) * (1 - i/height) + int(COLORS["secondary"][3:5], 16) * (i/height))
                    b = int(int(COLORS["primary"][5:7], 16) * (1 - i/height) + int(COLORS["secondary"][5:7], 16) * (i/height))
                    color = f"#{r:02x}{g:02x}{b:02x}"
                    self.canvas.create_line(0, i, width, i, fill=color)
                
                # Add some decorative elements
                self.canvas.create_oval(width-300, -100, width+100, 100, fill=COLORS["accent"], outline="")
                self.canvas.create_oval(-100, height-100, 200, height+100, fill=COLORS["accent"], outline="")
            else:
                # Load and display the background image
                bg_image = Image.open(bg_image_path)
                bg_image = bg_image.resize((self.root.winfo_screenwidth(), self.root.winfo_screenheight()), Image.Resampling.LANCZOS)
                
                # Apply a slight darkening effect to make text more readable
                # Use a simple approach without ImageEnhance
                # Convert to RGBA to apply alpha channel for darkening
                if bg_image.mode != 'RGBA':
                    bg_image = bg_image.convert('RGBA')
                
                # Create a dark overlay
                overlay = Image.new('RGBA', bg_image.size, (0, 0, 0, 64))  # Black with alpha
                bg_image = Image.alpha_composite(bg_image, overlay)
                
                self.bg_photo = ImageTk.PhotoImage(bg_image)
                self.canvas.create_image(0, 0, image=self.bg_photo, anchor=tk.NW)
                
        except Exception as e:
            print(f"Error setting up background: {e}")
            # Fallback to solid color background
            self.canvas.configure(bg=COLORS["primary"])
    
    def configure_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure dark entry style
        style.configure('Dark.TEntry', 
                       fieldbackground=COLORS["input_bg"],
                       foreground=COLORS["text"],
                       borderwidth=1,
                       focusthickness=2,
                       focuscolor=COLORS["accent"])
        
        # Configure dark checkbox style
        style.configure('Dark.TCheckbutton',
                       background=COLORS["card_bg"],
                       foreground=COLORS["text_secondary"],
                       focuscolor=COLORS["card_bg"])
        
        style.map('Dark.TCheckbutton',
                 background=[('active', COLORS["card_bg"])],
                 foreground=[('active', COLORS["text"])])
        
        # Apply styles to widgets
        self.email_entry.configure(style='Dark.TEntry')
        self.password_entry.configure(style='Dark.TEntry')
    
    def add_decorative_elements(self):
        # Add some modern decorative elements to the login container
        decor1 = tk.Frame(self.login_container, bg=COLORS["accent"], width=5, height=80)
        decor1.place(x=0, y=50)
        
        decor2 = tk.Frame(self.login_container, bg=COLORS["accent"], width=80, height=5)
        decor2.place(x=0, y=50)
        
        decor3 = tk.Frame(self.login_container, bg=COLORS["accent"], width=5, height=80)
        decor3.place(x=395, y=370)
        
        decor4 = tk.Frame(self.login_container, bg=COLORS["accent"], width=80, height=5)
        decor4.place(x=315, y=370)
    
    def setup_focus_effects(self):
        # Add focus effects to entry fields
        for entry in [self.email_entry, self.password_entry]:
            entry.bind("<FocusIn>", lambda e: e.widget.configure(style='Focus.TEntry'))
            entry.bind("<FocusOut>", lambda e: e.widget.configure(style='Dark.TEntry'))
        
        # Configure focus style
        style = ttk.Style()
        style.configure('Focus.TEntry', 
                       fieldbackground=COLORS["input_bg"],
                       foreground=COLORS["text"],
                       borderwidth=2,
                       focusthickness=2,
                       focuscolor=COLORS["accent"])
    
    def show_register(self):
        # Placeholder for registration functionality
        messagebox.showinfo("Registration", "Registration feature would be implemented here")
    
    def attempt_login(self):
        email = self.email_entry.get().strip().lower()
        password = self.password_entry.get().strip()
        
        if not email or not password:
            self.status_label.config(text="Please enter both email and password")
            return
            
        try:
            self.cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            user = self.cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                self.status_label.config(text="Login successful!", fg=COLORS["success"])
                self.root.after(1000, lambda: self.on_login_success(user))
            else:
                self.status_label.config(text="Invalid email or password")
        except Exception as e:
            messagebox.showerror("Error", f"Login failed: {str(e)}")

class ModernBookingSystem:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.root.title(f"Solomon Transit - Welcome {user['name']}")
        self.root.state('zoomed')
        self.root.configure(bg=COLORS["primary"])
        
        self.system_tray = SystemTrayNotification(root)
        self.root.system_tray = self.system_tray
        
        # Configure root window to expand properly
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Custom fonts
        self.title_font = ("Helvetica", 18, "bold")
        self.subtitle_font = ("Helvetica", 12)
        self.button_font = ("Helvetica", 12, "bold")
            
        # Configure styles
        self.configure_styles()
        
        # Initialize booking type variable
        self.booking_type_var = tk.StringVar(value="daily")
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area with proper expansion
        self.main_content = tk.Frame(self.root, bg=COLORS["primary"])
        self.main_content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.main_content.grid_rowconfigure(0, weight=1)
        self.main_content.grid_columnconfigure(0, weight=1)
        
        # Header
        self.header = tk.Frame(self.main_content, bg=COLORS["secondary"], padx=20, pady=15)
        self.header.pack(fill=tk.X)
        
        tk.Label(self.header, text=f"WELCOME {user['name'].upper()}", 
                font=self.title_font, fg=COLORS["text"], bg=COLORS["secondary"]).pack(side=tk.LEFT)
        
        # Current date
        current_date = datetime.now().strftime("%A, %B %d, %Y")
        date_label = tk.Label(self.header, text=current_date, font=("Helvetica", 10),
                             fg=COLORS["text_secondary"], bg=COLORS["secondary"])
        date_label.pack(side=tk.RIGHT, padx=10)
        
        # Logout button
        logout_btn = tk.Button(self.header, text="LOGOUT", font=("Helvetica", 10, "bold"),
                              bg=COLORS["accent"], fg="white", bd=0, padx=15, pady=4,
                              command=self.logout, cursor="hand2",
                              activebackground="#6a1cb9", activeforeground="white")
        logout_btn.pack(side=tk.RIGHT, padx=10)
        
        # Create tabs with scrollable frames
        self.notebook = ttk.Notebook(self.main_content)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Initialize all tabs
        self.create_booking_tab()
        self.create_view_tab()
        if user.get('is_admin'):
            self.create_rooms_tab()
            self.create_payments_tab()
            self.create_users_tab()
            self.create_receipts_tab()
        
        # Database connection
        self.db_connection = get_db_connection()
        self.cursor = self.db_connection.cursor(dictionary=True)
        
        # Load initial data
        self.load_bookings()
        if user.get('is_admin'):
            self.load_rooms()
            self.load_payments()
            self.load_users()
            self.load_receipts()
    
    def configure_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure notebook style
        style.configure('TNotebook', background=COLORS["primary"], borderwidth=0)
        style.configure('TNotebook.Tab', 
                       font=self.subtitle_font, 
                       padding=[15, 5],
                       background=COLORS["secondary"],
                       foreground=COLORS["text_secondary"],
                       borderwidth=0)
        style.map('TNotebook.Tab', 
                 background=[('selected', COLORS["card_bg"]), ('active', COLORS["dark"])],
                 foreground=[('selected', COLORS["accent"]), ('active', COLORS["text"])])
        
        # Configure treeview style
        style.configure("Treeview", 
                      font=self.subtitle_font,
                      rowheight=25,
                      background=COLORS["card_bg"],
                      fieldbackground=COLORS["card_bg"],
                      foreground=COLORS["text"],
                      borderwidth=0)
        style.configure("Treeview.Heading", 
                      font=self.button_font,
                      background=COLORS["dark"],
                      foreground=COLORS["text"],
                      relief="flat",
                      borderwidth=0)
        style.map("Treeview", 
                 background=[('selected', COLORS["accent"])],
                 foreground=[('selected', 'white')])
        
        # Configure button styles
        style.configure('Accent.TButton', 
                      font=self.button_font,
                      foreground='white',
                      background=COLORS["accent"],
                      borderwidth=0,
                      focusthickness=3,
                      focuscolor='none')
        style.map('Accent.TButton',
                background=[('active', COLORS["accent"]), ('pressed', "#6a1cb9")])
        
        style.configure('Danger.TButton', 
                      font=self.button_font,
                      foreground='white',
                      background=COLORS["danger"],
                      borderwidth=0)
        style.map('Danger.TButton',
                background=[('active', COLORS["danger"]), ('pressed', '#c0392b')])
        
        # Configure labelframe style
        style.configure('TLabelframe', 
                      background=COLORS["primary"],
                      foreground=COLORS["text"])
        style.configure('TLabelframe.Label', 
                      background=COLORS["primary"],
                      foreground=COLORS["accent"],
                      font=("Helvetica", 11, "bold"))
    
    def create_sidebar(self):
        self.sidebar = tk.Frame(self.root, bg=COLORS["secondary"], width=250)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        
        # Make sidebar expand vertically
        self.sidebar.pack_propagate(False)
        
        # Logo
        logo_frame = tk.Frame(self.sidebar, bg=COLORS["secondary"], padx=20, pady=30)
        logo_frame.pack(fill=tk.X)
        
        tk.Label(logo_frame, text="SOLOMON TRANSIT", font=("Helvetica", 15, "bold"), 
                fg="white", bg=COLORS["secondary"]).pack()
        tk.Label(logo_frame, text="Student Accommodations", font=("Helvetica", 11, "bold"), 
                fg=COLORS["text_secondary"], bg=COLORS["secondary"]).pack(pady=(5, 20))
        
        # Navigation buttons
        nav_frame = tk.Frame(self.sidebar, bg=COLORS["secondary"], padx=10, pady=20)
        nav_frame.pack(fill=tk.X)
        
        buttons = [
            ("📅 BOOKINGS", lambda: self.notebook.select(0)),
            ("👤 MY BOOKINGS", lambda: self.notebook.select(1)),
        ]
        
        if self.user.get('is_admin'):
            admin_buttons = [
                ("🏨 ROOMS", lambda: self.notebook.select(2)),
                ("💳 PAYMENTS", lambda: self.notebook.select(3)),
                ("👥 USERS", lambda: self.notebook.select(4)),
                ("🧾 RECEIPTS", lambda: self.notebook.select(5)),
            ]
            buttons.extend(admin_buttons)
        
        for text, command in buttons:
            btn = tk.Button(nav_frame, text=text, font=("Helvetica", 11),
                          bg=COLORS["secondary"], fg=COLORS["text"], bd=0,
                          anchor='w', padx=20, pady=12,
                          command=command, cursor="hand2")
            btn.pack(fill=tk.X, pady=2)
            
            # Add hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=COLORS["dark"], fg=COLORS["accent"]))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=COLORS["secondary"], fg=COLORS["text"]))
        
        # Add user info at bottom
        user_frame = tk.Frame(self.sidebar, bg=COLORS["dark"], padx=15, pady=10)
        user_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        tk.Label(user_frame, text=f"Logged in as:", font=("Helvetica", 9),
                fg=COLORS["text_secondary"], bg=COLORS["dark"]).pack(anchor='w')
        tk.Label(user_frame, text=f"{self.user['name']}", font=("Helvetica", 10, "bold"),
                fg=COLORS["text"], bg=COLORS["dark"]).pack(anchor='w')
        tk.Label(user_frame, text=f"{self.user['email']}", font=("Helvetica", 9),
                fg=COLORS["text_secondary"], bg=COLORS["dark"]).pack(anchor='w')
        
        if self.user.get('is_admin'):
            tk.Label(user_frame, text="ADMINISTRATOR", font=("Helvetica", 9, "bold"),
                    fg=COLORS["accent"], bg=COLORS["dark"]).pack(anchor='w', pady=(5, 0))
    
    def create_booking_tab(self):
        self.booking_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.booking_tab, text="New Booking")
        
        # Make the tab content expandable
        self.booking_tab.grid_rowconfigure(0, weight=1)
        self.booking_tab.grid_columnconfigure(0, weight=1)
        
        # Create a container frame with scrollbar
        container = tk.Frame(self.booking_tab, bg=COLORS["primary"])
        container.pack(fill='both', expand=True)
        
        # Create a canvas
        canvas = tk.Canvas(container, bg=COLORS["primary"], highlightthickness=0)
        canvas.pack(side='left', fill='both', expand=True)
        
        # Add a scrollbar
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=canvas.yview)
        scrollbar.pack(side='right', fill='y')
        
        # Configure the canvas
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        
        # Create another frame inside the canvas
        scrollable_frame = tk.Frame(canvas, bg=COLORS["primary"])
        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        
        # Guest Information Frame
        guest_frame = ttk.LabelFrame(scrollable_frame, text="Guest Information", padding=(20, 15))
        guest_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(guest_frame, text="Guest Name:", foreground=COLORS["text"], background=COLORS["primary"]).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.guest_name = ttk.Entry(guest_frame, font=self.subtitle_font)
        self.guest_name.grid(row=0, column=1, padx=5, pady=5, sticky='we')

        # Email field
        ttk.Label(guest_frame, text="Email:", foreground=COLORS["text"], background=COLORS["primary"]).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.guest_email = ttk.Entry(guest_frame, font=self.subtitle_font)
        self.guest_email.grid(row=1, column=1, padx=5, pady=5, sticky='we')
            
        ttk.Label(guest_frame, text="Contact Number:", foreground=COLORS["text"], background=COLORS["primary"]).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.contact_number = ttk.Entry(guest_frame, font=self.subtitle_font)
        self.contact_number.grid(row=2, column=1, padx=5, pady=5, sticky='we')
        
        # Booking Type Selection
        booking_type_frame = tk.Frame(guest_frame, bg=COLORS["card_bg"])
        booking_type_frame.grid(row=3, column=0, columnspan=2, sticky='we', pady=(10, 0))

        tk.Label(booking_type_frame, text="Booking Type:", font=self.subtitle_font, 
                fg=COLORS["text_secondary"], bg=COLORS["card_bg"], anchor='w').pack(fill=tk.X)

        # Create a frame for radio buttons
        type_radio_frame = tk.Frame(booking_type_frame, bg=COLORS["card_bg"])
        type_radio_frame.pack(fill=tk.X, pady=(5, 0))

        # Radio buttons
        daily_radio = ttk.Radiobutton(type_radio_frame, text="Daily Booking", 
                                     variable=self.booking_type_var, value="daily",
                                     command=self.on_booking_type_change)
        daily_radio.pack(side=tk.LEFT, padx=(0, 20))

        monthly_radio = ttk.Radiobutton(type_radio_frame, text="Monthly Booking", 
                                       variable=self.booking_type_var, value="monthly",
                                       command=self.on_booking_type_change)
        monthly_radio.pack(side=tk.LEFT)
        
        # Dates Frame
        self.dates_frame = ttk.LabelFrame(scrollable_frame, text="Booking Dates", padding=(20, 15))
        self.dates_frame.pack(fill='x', padx=20, pady=10)
        
        # Store references to the labels
        self.check_in_label = ttk.Label(self.dates_frame, text="Check-in Date:", 
                                       foreground=COLORS["text"], background=COLORS["primary"])
        self.check_in_label.grid(row=0, column=0, padx=5, pady=5)

        self.check_in_cal = Calendar(self.dates_frame, selectmode='day', date_pattern='yyyy-mm-dd',
                                   font=self.subtitle_font, background=COLORS["dark"],
                                   foreground=COLORS["text"], headersbackground=COLORS["dark"],
                                   normalbackground=COLORS["card_bg"], weekendbackground=COLORS["card_bg"],
                                   selectbackground=COLORS["accent"])
        self.check_in_cal.grid(row=1, column=0, padx=5, pady=5)

        self.check_out_label = ttk.Label(self.dates_frame, text="Check-out Date:", 
                                        foreground=COLORS["text"], background=COLORS["primary"])
        self.check_out_label.grid(row=0, column=1, padx=5, pady=5)

        self.check_out_cal = Calendar(self.dates_frame, selectmode='day', date_pattern='yyyy-mm-dd',
                                    font=self.subtitle_font, background=COLORS["dark"],
                                    foreground=COLORS["text"], headersbackground=COLORS["dark"],
                                    normalbackground=COLORS["card_bg"], weekendbackground=COLORS["card_bg"],
                                    selectbackground=COLORS["accent"])
        self.check_out_cal.grid(row=1, column=1, padx=5, pady=5)
        
        # Search Button
        self.search_btn = ttk.Button(self.dates_frame, text="🔍 Search Available Rooms", 
                                    command=self.search_available_rooms, style='Accent.TButton')
        self.search_btn.grid(row=2, column=0, columnspan=2, pady=10)
        
        # Available Rooms Frame
        rooms_frame = ttk.LabelFrame(scrollable_frame, text="Available Rooms", padding=(20, 15))
        rooms_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Create a treeview for available rooms with monthly rates
        columns = ('room_number', 'room_type', 'capacity', 'daily_price', 'monthly_rate')
        self.available_rooms_tree = ttk.Treeview(rooms_frame, columns=columns, show='headings', height=5)
        
        # Define headings
        self.available_rooms_tree.heading('room_number', text='Room Number')
        self.available_rooms_tree.heading('room_type', text='Room Type')
        self.available_rooms_tree.heading('capacity', text='Capacity')
        self.available_rooms_tree.heading('daily_price', text='Daily Price')
        self.available_rooms_tree.heading('monthly_rate', text='Monthly Rate')
        
        # Set column widths
        self.available_rooms_tree.column('room_number', width=100)
        self.available_rooms_tree.column('room_type', width=150)
        self.available_rooms_tree.column('capacity', width=80)
        self.available_rooms_tree.column('daily_price', width=80)
        self.available_rooms_tree.column('monthly_rate', width=80)
        
        self.available_rooms_tree.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Booking Summary Frame
        summary_frame = ttk.LabelFrame(scrollable_frame, text="Booking Summary", padding=(20, 15))
        summary_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(summary_frame, text="Selected Room:", foreground=COLORS["text"], background=COLORS["primary"]).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.selected_room_label = ttk.Label(summary_frame, text="None", font=self.subtitle_font, foreground=COLORS["accent"], background=COLORS["primary"])
        self.selected_room_label.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(summary_frame, text="Price:", foreground=COLORS["text"], background=COLORS["primary"]).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.price_label = ttk.Label(summary_frame, text="$0.00", font=self.subtitle_font, foreground=COLORS["accent"], background=COLORS["primary"])
        self.price_label.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(summary_frame, text="Duration:", foreground=COLORS["text"], background=COLORS["primary"]).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.nights_label = ttk.Label(summary_frame, text="0", font=self.subtitle_font, foreground=COLORS["accent"], background=COLORS["primary"])
        self.nights_label.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Label(summary_frame, text="Total Price:", foreground=COLORS["text"], background=COLORS["primary"]).grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.total_price_label = ttk.Label(summary_frame, text="$0.00", font=self.subtitle_font, foreground=COLORS["accent"], background=COLORS["primary"])
        self.total_price_label.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Confirm Button
        confirm_btn = ttk.Button(scrollable_frame, text="✅ Confirm Booking", command=self.confirm_booking, 
                  style='Accent.TButton')
        confirm_btn.pack(pady=20, padx=20, fill=tk.X)
        
        # Bind room selection event
        self.available_rooms_tree.bind('<<TreeviewSelect>>', self.on_room_select)
        
        # Configure the scrollable frame to update scrollregion
        scrollable_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
    
    def on_booking_type_change(self):
        """Update the interface when booking type changes"""
        booking_type = self.booking_type_var.get()
        
        # Update date labels based on booking type
        if booking_type == "monthly":
            self.check_in_label.config(text="Start Date:")
            self.check_out_label.config(text="End Date:")
            self.search_btn.config(text="🔍 Search Available Rooms (Monthly)")
        else:
            self.check_in_label.config(text="Check-in Date:")
            self.check_out_label.config(text="Check-out Date:")
            self.search_btn.config(text="🔍 Search Available Rooms")
        
        # Refresh room selection if dates are selected
        if hasattr(self, 'selected_room') and self.selected_room:
            self.on_room_select(None)
    
    def search_available_rooms(self):
        try:
            # Get dates from calendars
            check_in_str = self.check_in_cal.get_date()
            check_out_str = self.check_out_cal.get_date()
            
            if not check_in_str or not check_out_str:
                messagebox.showerror("Error", "Please select both check-in and check-out dates")
                return
                
            check_in = datetime.strptime(check_in_str, '%Y-%m-%d').date()
            check_out = datetime.strptime(check_out_str, '%Y-%m-%d').date()
            
            if check_out <= check_in:
                messagebox.showerror("Error", "Check-out date must be after check-in date")
                return
                
            # Clear previous results
            for item in self.available_rooms_tree.get_children():
                self.available_rooms_tree.delete(item)
            
            # Query for available rooms
            query = """
            SELECT r.room_id, r.room_number, r.room_type, r.capacity, r.price, r.monthly_rate
            FROM rooms r
            WHERE r.status = 'available'
            AND r.room_id NOT IN (
                SELECT b.room_id
                FROM bookings b
                WHERE b.status = 'confirmed'
                AND (
                    (b.check_in < %s AND b.check_out > %s) OR
                    (b.check_in >= %s AND b.check_in < %s) OR
                    (b.check_out > %s AND b.check_out <= %s)
                )
            )
            """
            self.cursor.execute(query, (check_out, check_in, check_in, check_out, check_in, check_out))
            available_rooms = self.cursor.fetchall()
            
            if not available_rooms:
                messagebox.showinfo("Info", "No available rooms for the selected dates")
                return
            
            # Populate treeview with room_id in tags
            for room in available_rooms:
                self.available_rooms_tree.insert('', 'end', values=(
                    room['room_number'],
                    room['room_type'],
                    room['capacity'],
                    f"${room['price']:.2f}",
                    f"${room['monthly_rate']:.2f}" if room['monthly_rate'] else "N/A"
                ), tags=(room['room_id'],))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to search available rooms: {str(e)}")
            print(f"Error details: {e}")
    
    def on_room_select(self, event):
        selection = self.available_rooms_tree.selection()
        if not selection:
            return
        
        try:
            selected_item = self.available_rooms_tree.item(selection[0])
            room_number = selected_item['values'][0]
            room_type = selected_item['values'][1]
            
            # Get room_id from tags to fetch full room details from database
            room_id = selected_item['tags'][0] if selected_item['tags'] else None
            
            if not room_id:
                return
                
            # Fetch complete room details from database
            self.cursor.execute("SELECT * FROM rooms WHERE room_id = %s", (room_id,))
            room = self.cursor.fetchone()
            
            if not room:
                return
            
            # Get booking type
            booking_type = self.booking_type_var.get()
            
            # Use appropriate price based on booking type
            if booking_type == "monthly":
                price = float(room['monthly_rate']) if room['monthly_rate'] else 0.0
                price_label = "Monthly Rate"
            else:
                price = float(room['price']) if room['price'] else 0.0
                price_label = "Price per Night"
            
            self.selected_room_label.config(text=f"{room_number} - {room_type}")
            self.price_label.config(text=f"${price:.2f} ({price_label})")
            
            # Calculate total based on booking type
            try:
                check_in_str = self.check_in_cal.get_date()
                check_out_str = self.check_out_cal.get_date()
                
                if not check_in_str or not check_out_str:
                    return
                    
                check_in = datetime.strptime(check_in_str, '%Y-%m-%d').date()
                check_out = datetime.strptime(check_out_str, '%Y-%m-%d').date()
                
                if booking_type == "monthly":
                    # For monthly bookings, calculate based on complete months
                    months = (check_out.year - check_in.year) * 12 + (check_out.month - check_in.month)
                    if check_out.day > check_in.day:
                        months += 1
                    total = months * price
                    self.nights_label.config(text=f"{months} month(s)")
                else:
                    # For daily bookings
                    nights = (check_out - check_in).days
                    total = nights * price
                    self.nights_label.config(text=f"{nights} night(s)")
                
                self.total_price_label.config(text=f"${total:.2f}")
                
            except ValueError:
                # Invalid dates
                self.nights_label.config(text="0")
                self.total_price_label.config(text="$0.00")
                
        except Exception as e:
            print(f"Error in room selection: {e}")
            # Reset labels on error
            self.selected_room_label.config(text="None")
            self.price_label.config(text="$0.00")
            self.nights_label.config(text="0")
            self.total_price_label.config(text="$0.00")
    
    def confirm_booking(self):
        try:
            # Validate guest info
            guest_name = self.guest_name.get().strip()
            contact_number = self.contact_number.get().strip()
            
            if not guest_name or not contact_number:
                messagebox.showerror("Error", "Please enter guest name and contact number")
                return
            
            # Validate room selection
            selection = self.available_rooms_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a room")
                return
            
            selected_item = self.available_rooms_tree.item(selection[0])
            room_id = selected_item['tags'][0]
            
            # Validate dates
            check_in = datetime.strptime(self.check_in_cal.get_date(), '%Y-%m-%d').date()
            check_out = datetime.strptime(self.check_out_cal.get_date(), '%Y-%m-%d').date()
            
            if check_out <= check_in:
                messagebox.showerror("Error", "Check-out date must be after check-in date")
                return
            
            # Get booking type
            booking_type = self.booking_type_var.get()
            
            # Get room details for price calculation
            self.cursor.execute("SELECT * FROM rooms WHERE room_id = %s", (room_id,))
            room = self.cursor.fetchone()
            
            if not room:
                messagebox.showerror("Error", "Room not found")
                return
            
            # Calculate total based on booking type
            if booking_type == "monthly":
                months = (check_out.year - check_in.year) * 12 + (check_out.month - check_in.month)
                if check_out.day > check_in.day:
                    months += 1
                total_price = months * room['monthly_rate']
            else:
                nights = (check_out - check_in).days
                total_price = nights * room['price']
            
            # First find or create user
            self.cursor.execute("SELECT user_id FROM users WHERE email = %s", (f"{guest_name.replace(' ', '').lower()}@solomon.com",))
            user = self.cursor.fetchone()
            
            if not user:
                self.cursor.execute("""
                INSERT INTO users (name, email, password, phone)
                VALUES (%s, %s, %s, %s)
                """, (guest_name, f"{guest_name.replace(' ', '').lower()}@solomon.com", "temp123", contact_number))
                user_id = self.cursor.lastrowid
            else:
                user_id = user['user_id']
            
            # Insert booking with booking type
            query = """
            INSERT INTO bookings 
            (user_id, room_id, check_in, check_out, booking_type, status, payment_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            values = (
                user_id,
                room_id,
                check_in,
                check_out,
                booking_type,
                'confirmed',
                'pending'
            )
            self.cursor.execute(query, values)
            booking_id = self.cursor.lastrowid
            
            # Insert payment record
            payment_query = """
            INSERT INTO payments 
            (booking_id, amount, status)
            VALUES (%s, %s, %s)
            """
            self.cursor.execute(payment_query, (booking_id, total_price, 'pending'))
            
            # Update room status
            self.cursor.execute("UPDATE rooms SET status = 'occupied' WHERE room_id = %s", (room_id,))
            
            self.db_connection.commit()

            # SUCCESS MESSAGE AND NOTIFICATIONS
            booking_type_display = "Monthly" if booking_type == "monthly" else "Daily"
            success_message = f"Booking confirmed for Room {room['room_number']}\nType: {booking_type_display}\nTotal: ${total_price:.2f}\nBooking ID: {booking_id}"
            messagebox.showinfo("Success", success_message)

            # Show desktop notification
            notification_system.show_desktop_notification(
                "New Booking Created",
                f"Room {room['room_number']} ({booking_type_display}) booked by {guest_name}\nBooking ID: {booking_id}",
                self.root
            )
            
            # Send email notification (in background thread)
            if self.user.get('is_admin'):
                # Get user email for notification
                self.cursor.execute("SELECT email FROM users WHERE user_id = %s", (user_id,))
                user_data = self.cursor.fetchone()
                
                if user_data:
                    booking_details = {
                        'booking_id': booking_id,
                        'room_number': room['room_number'],
                        'room_type': room['room_type'],
                        'check_in': str(check_in),
                        'check_out': str(check_out),
                        'booking_type': booking_type,
                        'total_amount': total_price
                    }
                    
                    # Send email in background thread
                    email_thread = threading.Thread(
                        target=notification_system.send_booking_confirmation_email,
                        args=(user_data['email'], guest_name, booking_details),
                        daemon=True
                    )
                    email_thread.start()

            # Clear form
            self.guest_name.delete(0, tk.END)
            self.guest_email.delete(0, tk.END)
            self.contact_number.delete(0, tk.END)
            for item in self.available_rooms_tree.get_children():
                self.available_rooms_tree.delete(item)
            self.selected_room_label.config(text="None")
            self.price_label.config(text="$0.00")
            self.nights_label.config(text="0")
            self.total_price_label.config(text="$0.00")
            
            # Refresh all views
            self.load_bookings()
            self.load_payments()
            self.load_rooms()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to confirm booking: {str(e)}")
            print(f"Error details: {e}")
            self.db_connection.rollback()

    def create_view_tab(self):
        self.view_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.view_tab, text="Bookings")
        
        # Create a container frame with scrollbar
        container = tk.Frame(self.view_tab)
        container.pack(fill='both', expand=True)
        
        # Bookings Treeview
        columns = ('booking_id', 'room_number', 'guest_name', 'check_in', 'check_out', 'booking_type', 'status', 'payment_status')
        self.bookings_tree = ttk.Treeview(container, columns=columns, show='headings')
        
        # Define headings
        self.bookings_tree.heading('booking_id', text='Booking ID')
        self.bookings_tree.heading('room_number', text='Room')
        self.bookings_tree.heading('guest_name', text='Guest Name')
        self.bookings_tree.heading('check_in', text='Check-in')
        self.bookings_tree.heading('check_out', text='Check-out')
        self.bookings_tree.heading('booking_type', text='Type')
        self.bookings_tree.heading('status', text='Status')
        self.bookings_tree.heading('payment_status', text='Payment')
        
        # Set column widths
        self.bookings_tree.column('booking_id', width=80, anchor='center')
        self.bookings_tree.column('room_number', width=80, anchor='center')
        self.bookings_tree.column('guest_name', width=150, anchor='w')
        self.bookings_tree.column('check_in', width=100, anchor='center')
        self.bookings_tree.column('check_out', width=100, anchor='center')
        self.bookings_tree.column('booking_type', width=80, anchor='center')
        self.bookings_tree.column('status', width=100, anchor='center')
        self.bookings_tree.column('payment_status', width=100, anchor='center')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=self.bookings_tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.bookings_tree.configure(yscrollcommand=scrollbar.set)
        
        self.bookings_tree.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Button Frame
        button_frame = ttk.Frame(self.view_tab)
        button_frame.pack(fill='x', padx=20, pady=10)
    
        ttk.Button(button_frame, text="Cancel Booking", command=self.cancel_booking, 
              style='Danger.TButton').pack(side='left', padx=5)
    
        ttk.Button(button_frame, text="Make Payment", command=self.make_payment,
              style='Accent.TButton').pack(side='left', padx=5)
    
        ttk.Button(button_frame, text="Edit Booking", command=self.edit_booking,
              style='Accent.TButton').pack(side='left', padx=5)
    
        ttk.Button(button_frame, text="🗑️ Delete Booking", command=self.delete_booking,
              style='Danger.TButton').pack(side='left', padx=5)
    
        ttk.Button(button_frame, text="Refresh", command=self.load_bookings,
              style='Accent.TButton').pack(side='right', padx=5)
    
    def create_rooms_tab(self):
        self.rooms_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.rooms_tab, text="Rooms")
        
        # Create a container frame with scrollbar
        container = tk.Frame(self.rooms_tab)
        container.pack(fill='both', expand=True)
        
        # Rooms Treeview
        columns = ('room_id', 'room_number', 'room_type', 'capacity', 'price', 'monthly_rate', 'status')
        self.rooms_tree = ttk.Treeview(container, columns=columns, show='headings')
        
        # Define headings
        self.rooms_tree.heading('room_id', text='ID')
        self.rooms_tree.heading('room_number', text='Room Number')
        self.rooms_tree.heading('room_type', text='Type')
        self.rooms_tree.heading('capacity', text='Capacity')
        self.rooms_tree.heading('price', text='Daily Price')
        self.rooms_tree.heading('monthly_rate', text='Monthly Rate')
        self.rooms_tree.heading('status', text='Status')
        
        # Set column widths
        self.rooms_tree.column('room_id', width=50, anchor='center')
        self.rooms_tree.column('room_number', width=80, anchor='center')
        self.rooms_tree.column('room_type', width=120, anchor='w')
        self.rooms_tree.column('capacity', width=80, anchor='center')
        self.rooms_tree.column('price', width=80, anchor='center')
        self.rooms_tree.column('monthly_rate', width=80, anchor='center')
        self.rooms_tree.column('status', width=100, anchor='center')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=self.rooms_tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.rooms_tree.configure(yscrollcommand=scrollbar.set)
        
        self.rooms_tree.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Button Frame
        button_frame = ttk.Frame(self.rooms_tab)
        button_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(button_frame, text="Add Room", command=self.add_room,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Update Status", command=self.update_room_status,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Edit Room", command=self.edit_room,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Delete Room", command=self.delete_room,
                  style='Danger.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.load_rooms,
                  style='Accent.TButton').pack(side='right', padx=5)
    
    def create_payments_tab(self):
        self.payments_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.payments_tab, text="Payments")
        
        # Create a container frame with scrollbar
        container = tk.Frame(self.payments_tab)
        container.pack(fill='both', expand=True)
        
        # Payments Treeview
        columns = ('payment_id', 'booking_id', 'amount', 'method', 'status', 'created_at')
        self.payments_tree = ttk.Treeview(container, columns=columns, show='headings')
        
        # Define headings
        self.payments_tree.heading('payment_id', text='Payment ID')
        self.payments_tree.heading('booking_id', text='Booking ID')
        self.payments_tree.heading('amount', text='Amount')
        self.payments_tree.heading('method', text='Method')
        self.payments_tree.heading('status', text='Status')
        self.payments_tree.heading('created_at', text='Date')
        
        # Set column widths
        self.payments_tree.column('payment_id', width=80, anchor='center')
        self.payments_tree.column('booking_id', width=80, anchor='center')
        self.payments_tree.column('amount', width=100, anchor='center')
        self.payments_tree.column('method', width=100, anchor='center')
        self.payments_tree.column('status', width=100, anchor='center')
        self.payments_tree.column('created_at', width=120, anchor='center')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=self.payments_tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.payments_tree.configure(yscrollcommand=scrollbar.set)
        
        self.payments_tree.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Button Frame
        button_frame = ttk.Frame(self.payments_tab)
        button_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(button_frame, text="Mark as Paid", command=self.mark_payment_paid,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Mark as Pending", command=self.mark_payment_pending,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Refund Payment", command=self.refund_payment,
                  style='Danger.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.load_payments,
                  style='Accent.TButton').pack(side='right', padx=5)
    
    def create_users_tab(self):
        self.users_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.users_tab, text="Users")
        
        # Create a container frame with scrollbar
        container = tk.Frame(self.users_tab)
        container.pack(fill='both', expand=True)
        
        # Users Treeview
        columns = ('user_id', 'name', 'email', 'phone', 'is_admin')
        self.users_tree = ttk.Treeview(container, columns=columns, show='headings')
        
        # Define headings
        self.users_tree.heading('user_id', text='ID')
        self.users_tree.heading('name', text='Name')
        self.users_tree.heading('email', text='Email')
        self.users_tree.heading('phone', text='Phone')
        self.users_tree.heading('is_admin', text='Admin')
        
        # Set column widths
        self.users_tree.column('user_id', width=50, anchor='center')
        self.users_tree.column('name', width=150, anchor='w')
        self.users_tree.column('email', width=200, anchor='w')
        self.users_tree.column('phone', width=100, anchor='center')
        self.users_tree.column('is_admin', width=80, anchor='center')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=self.users_tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.users_tree.configure(yscrollcommand=scrollbar.set)
        
        self.users_tree.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Button Frame
        button_frame = ttk.Frame(self.users_tab)
        button_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(button_frame, text="Add User", command=self.add_user,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Toggle Admin", command=self.toggle_admin,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Edit User", command=self.edit_user,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Delete User", command=self.delete_user,
                  style='Danger.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.load_users,
                  style='Accent.TButton').pack(side='right', padx=5)
    
    def create_receipts_tab(self):
        """Create a tab for viewing and downloading receipts"""
        if not self.user.get('is_admin'):
            return
            
        self.receipts_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.receipts_tab, text="Receipts")
        
        # Create a container frame with scrollbar
        container = tk.Frame(self.receipts_tab)
        container.pack(fill='both', expand=True)
        
        # Payments Treeview with receipt information
        columns = ('payment_id', 'booking_id', 'user_name', 'amount', 'method', 'status', 'receipt_filename')
        self.receipts_tree = ttk.Treeview(container, columns=columns, show='headings')
        
        # Define headings
        self.receipts_tree.heading('payment_id', text='Payment ID')
        self.receipts_tree.heading('booking_id', text='Booking ID')
        self.receipts_tree.heading('user_name', text='User')
        self.receipts_tree.heading('amount', text='Amount')
        self.receipts_tree.heading('method', text='Method')
        self.receipts_tree.heading('status', text='Status')
        self.receipts_tree.heading('receipt_filename', text='Receipt')
        
        # Set column widths
        self.receipts_tree.column('payment_id', width=80, anchor='center')
        self.receipts_tree.column('booking_id', width=80, anchor='center')
        self.receipts_tree.column('user_name', width=150, anchor='w')
        self.receipts_tree.column('amount', width=100, anchor='center')
        self.receipts_tree.column('method', width=100, anchor='center')
        self.receipts_tree.column('status', width=100, anchor='center')
        self.receipts_tree.column('receipt_filename', width=200, anchor='w')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=self.receipts_tree.yview)
        scrollbar.pack(side='right', fill='y')
        self.receipts_tree.configure(yscrollcommand=scrollbar.set)
        
        self.receipts_tree.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Button Frame
        button_frame = ttk.Frame(self.receipts_tab)
        button_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(button_frame, text="View Receipt", command=self.view_receipt,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Download Receipt", command=self.download_receipt,
                  style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="Refresh", command=self.load_receipts,
                  style='Accent.TButton').pack(side='right', padx=5)
    
    def load_receipts(self):
        """Load receipts data into the treeview"""
        try:
            # Clear current items
            for item in self.receipts_tree.get_children():
                self.receipts_tree.delete(item)
            
            # Fetch payments with receipt information
            query = """
            SELECT p.payment_id, p.booking_id, p.amount, p.method, p.status, p.receipt_filename,
                   u.name as user_name
            FROM payments p
            JOIN bookings b ON p.booking_id = b.booking_id
            JOIN users u ON b.user_id = u.user_id
            WHERE p.receipt_filename IS NOT NULL
            ORDER BY p.created_at DESC
            """
            
            self.cursor.execute(query)
            payments = self.cursor.fetchall()
            
            # Add to treeview
            for payment in payments:
                self.receipts_tree.insert('', 'end', values=(
                    payment['payment_id'],
                    payment['booking_id'],
                    payment['user_name'],
                    f"${payment['amount']:.2f}",
                    payment['method'] or 'N/A',
                    payment['status'].capitalize(),
                    payment['receipt_filename']
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load receipts: {str(e)}")
    
    def view_receipt(self):
        """View the selected receipt"""
        try:
            # Get selected payment
            selection = self.receipts_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a receipt to view")
                return
            
            item = self.receipts_tree.item(selection[0])
            receipt_filename = item['values'][6]  # receipt_filename is the 7th column
            
            if not receipt_filename:
                messagebox.showinfo("Info", "No receipt available for this payment")
                return
            
            # Create a new window to display the receipt
            receipt_window = tk.Toplevel(self.root)
            receipt_window.title(f"Receipt - {receipt_filename}")
            receipt_window.geometry("800x600")
            
            # Create a frame for the receipt
            receipt_frame = ttk.Frame(receipt_window)
            receipt_frame.pack(fill='both', expand=True, padx=10, pady=10)
            
            # Try to display the image if it's an image file
            if receipt_filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                try:
                    receipt_path = os.path.join('static', 'uploads', 'receipts', receipt_filename)
                    
                    if not os.path.exists(receipt_path):
                        messagebox.showerror("Error", "Receipt file not found")
                        receipt_window.destroy()
                        return
                    
                    # Open and display the image
                    image = Image.open(receipt_path)
                    
                    # Resize image if it's too large
                    max_width, max_height = 750, 500
                    width, height = image.size
                    
                    if width > max_width or height > max_height:
                        ratio = min(max_width/width, max_height/height)
                        new_width = int(width * ratio)
                        new_height = int(height * ratio)
                        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    
                    photo = ImageTk.PhotoImage(image)
                    
                    # Create a label to display the image
                    image_label = ttk.Label(receipt_frame, image=photo)
                    image_label.image = photo  # Keep a reference to prevent garbage collection
                    image_label.pack(pady=10)
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to display image: {str(e)}")
                    receipt_window.destroy()
                    return
                    
            else:
                # For non-image files (like PDF), show a message with download option
                ttk.Label(receipt_frame, text="This receipt is in PDF format and cannot be previewed.", 
                         font=self.subtitle_font).pack(pady=20)
                ttk.Label(receipt_frame, text="Use the download button to save and view the file.", 
                         font=self.subtitle_font).pack(pady=10)
            
            # Add download button
            ttk.Button(receipt_frame, text="Download Receipt", 
                      command=lambda: self.download_selected_receipt(receipt_filename),
                      style='Accent.TButton').pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to view receipt: {str(e)}")
    
    def download_receipt(self):
        """Download the selected receipt"""
        try:
            # Get selected payment
            selection = self.receipts_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a receipt to download")
                return
            
            item = self.receipts_tree.item(selection[0])
            receipt_filename = item['values'][6]  # receipt_filename is the 7th column
            
            if not receipt_filename:
                messagebox.showinfo("Info", "No receipt available for this payment")
                return
            
            self.download_selected_receipt(receipt_filename)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to download receipt: {str(e)}")
    
    def download_selected_receipt(self, receipt_filename):
        """Download a specific receipt file"""
        try:
            receipt_path = os.path.join('static', 'uploads', 'receipts', receipt_filename)
            
            if not os.path.exists(receipt_path):
                messagebox.showerror("Error", "Receipt file not found")
                return
            
            # Ask user where to save the file
            save_path = filedialog.asksaveasfilename(
                initialfile=receipt_filename,
                title="Save Receipt As",
                filetypes=[("All files", "*.*")]
            )
            
            if save_path:
                shutil.copy2(receipt_path, save_path)
                messagebox.showinfo("Success", f"Receipt downloaded to {save_path}")
                
                # Ask if user wants to open the file
                if messagebox.askyesno("Open File", "Do you want to open the downloaded file?"):
                    webbrowser.open(save_path)
                    
        except Exception as e:
            messagebox.showerror("Error", f"Failed to download receipt: {str(e)}")
    
    def load_bookings(self):
        try:
            # Clear current items
            for item in self.bookings_tree.get_children():
                self.bookings_tree.delete(item)
            
            # Fetch bookings
            if self.user.get('is_admin'):
                query = """
                SELECT b.booking_id, r.room_number, u.name AS guest_name, 
                       b.check_in, b.check_out, b.booking_type, b.status, b.payment_status
                FROM bookings b
                JOIN rooms r ON b.room_id = r.room_id
                JOIN users u ON b.user_id = u.user_id
                ORDER BY b.check_in DESC
                """
                self.cursor.execute(query)
            else:
                query = """
                SELECT b.booking_id, r.room_number, u.name AS guest_name, 
                       b.check_in, b.check_out, b.booking_type, b.status, b.payment_status
                FROM bookings b
                JOIN rooms r ON b.room_id = r.room_id
                JOIN users u ON b.user_id = u.user_id
                WHERE b.user_id = %s
                ORDER BY b.check_in DESC
                """
                self.cursor.execute(query, (self.user['user_id'],))
            
            bookings = self.cursor.fetchall()
            
            # Add to treeview
            for booking in bookings:
                self.bookings_tree.insert('', 'end', values=(
                    booking['booking_id'],
                    booking['room_number'],
                    booking['guest_name'],
                    booking['check_in'],
                    booking['check_out'],
                    booking['booking_type'].capitalize() if booking['booking_type'] else 'Daily',
                    booking['status'].capitalize(),
                    booking['payment_status'].capitalize()
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load bookings: {str(e)}")
    
    def cancel_booking(self):
        try:
            # Get selected booking
            selection = self.bookings_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a booking to cancel")
                return
            
            item = self.bookings_tree.item(selection[0])
            booking_id = item['values'][0]
            
            # Confirm cancellation
            if not messagebox.askyesno("Confirm", "Are you sure you want to cancel this booking?"):
                return
            
            # Update booking status
            self.cursor.execute("""
            UPDATE bookings 
            SET status = 'cancelled'
            WHERE booking_id = %s
            """, (booking_id,))
            
            # Update room status if needed
            self.cursor.execute("""
            UPDATE rooms r
            JOIN bookings b ON r.room_id = b.room_id
            SET r.status = 'available'
            WHERE b.booking_id = %s AND b.status = 'cancelled'
            """, (booking_id,))
            
            self.db_connection.commit()
            messagebox.showinfo("Success", "Booking cancelled")
            self.load_bookings()
            self.load_rooms()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to cancel booking: {str(e)}")
            self.db_connection.rollback()
    
    def edit_booking(self):
        try:
            # Get selected booking
            selection = self.bookings_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a booking to edit")
                return
            
            item = self.bookings_tree.item(selection[0])
            booking_id = item['values'][0]
            
            # Get booking details
            self.cursor.execute("""
                SELECT b.*, r.room_number, r.room_type, r.price
                FROM bookings b
                JOIN rooms r ON b.room_id = r.room_id
                WHERE b.booking_id = %s
            """, (booking_id,))
            booking = self.cursor.fetchone()
            
            if not booking:
                messagebox.showerror("Error", "Booking not found")
                return
            
            # Create edit window
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Edit Booking")
            edit_window.geometry("600x400")
            
            # Booking details form
            ttk.Label(edit_window, text="Booking ID:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
            ttk.Label(edit_window, text=str(booking_id)).grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            ttk.Label(edit_window, text="Room:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
            ttk.Label(edit_window, text=f"{booking['room_number']} - {booking['room_type']}").grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            ttk.Label(edit_window, text="Current Check-in:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
            ttk.Label(edit_window, text=str(booking['check_in'])).grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            ttk.Label(edit_window, text="New Check-in:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
            new_check_in_cal = Calendar(edit_window, selectmode='day', date_pattern='yyyy-mm-dd',
                                      font=self.subtitle_font, background=COLORS["primary"],
                                      foreground='white', headersbackground=COLORS["primary"],
                                      normalbackground=COLORS["light"], weekendbackground=COLORS["light"])
            new_check_in_cal.grid(row=3, column=1, padx=5, pady=5)
            
            ttk.Label(edit_window, text="Current Check-out:").grid(row=4, column=0, padx=5, pady=5, sticky='e')
            ttk.Label(edit_window, text=str(booking['check_out'])).grid(row=4, column=1, padx=5, pady=5, sticky='w')
            
            ttk.Label(edit_window, text="New Check-out:").grid(row=5, column=0, padx=5, pady=5, sticky='e')
            new_check_out_cal = Calendar(edit_window, selectmode='day', date_pattern='yyyy-mm-dd',
                                       font=self.subtitle_font, background=COLORS["primary"],
                                       foreground='white', headersbackground=COLORS["primary"],
                                       normalbackground=COLORS["light"], weekendbackground=COLORS["light"])
            new_check_out_cal.grid(row=5, column=1, padx=5, pady=5)
            
            # Submit button
            def submit_edit():
                try:
                    new_check_in = new_check_in_cal.get_date()
                    new_check_out = new_check_out_cal.get_date()
                    
                    if not new_check_in or not new_check_out:
                        messagebox.showerror("Error", "Please select both check-in and check-out dates")
                        return
                    
                    check_in_date = datetime.strptime(new_check_in, '%Y-%m-%d').date()
                    check_out_date = datetime.strptime(new_check_out, '%Y-%m-%d').date()
                    
                    if check_out_date <= check_in_date:
                        messagebox.showerror("Error", "Check-out date must be after check-in date")
                        return
                    
                    # Check if room is available for new dates
                    self.cursor.execute("""
                        SELECT COUNT(*) AS count
                        FROM bookings b
                        WHERE b.room_id = %s
                        AND b.booking_id != %s
                        AND b.status = 'confirmed'
                        AND (
                            (b.check_in < %s AND b.check_out > %s) OR
                            (b.check_in >= %s AND b.check_in < %s) OR
                            (b.check_out > %s AND b.check_out <= %s)
                        )
                    """, (
                        booking['room_id'], booking_id,
                        check_out_date, check_in_date,
                        check_in_date, check_out_date,
                        check_in_date, check_out_date
                    ))
                    
                    conflict = self.cursor.fetchone()['count'] > 0
                    
                    if conflict:
                        messagebox.showerror("Error", "Room is not available for the selected dates")
                        return
                    
                    # Calculate new total price
                    nights = (check_out_date - check_in_date).days
                    total_price = nights * booking['price']
                    
                    # Update booking
                    self.cursor.execute("""
                        UPDATE bookings
                        SET check_in = %s, check_out = %s
                        WHERE booking_id = %s
                    """, (check_in_date, check_out_date, booking_id))
                    
                    # Update payment amount
                    self.cursor.execute("""
                        UPDATE payments
                        SET amount = %s
                        WHERE booking_id = %s
                    """, (total_price, booking_id))
                    
                    self.db_connection.commit()
                    messagebox.showinfo("Success", "Booking updated successfully")
                    edit_window.destroy()
                    self.load_bookings()
                    self.load_payments()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to update booking: {str(e)}")
                    self.db_connection.rollback()
            
            ttk.Button(edit_window, text="Update Booking", command=submit_edit,
                      style='Accent.TButton').grid(row=6, column=0, columnspan=2, pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to edit booking: {str(e)}")
            
    def delete_booking(self):
        """Delete a booking from the system"""
        try:
            # Get selected booking
            selection = self.bookings_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a booking to delete")
                return
            
            item = self.bookings_tree.item(selection[0])
            booking_id = item['values'][0]
            room_number = item['values'][1]
            guest_name = item['values'][2]
            payment_status = item['values'][7].lower()  # Get payment status
            
            # Confirm deletion based on payment status
            if payment_status == 'paid':
                response = messagebox.askyesno(
                    "Confirm Deletion", 
                    f"Booking #{booking_id} for {guest_name} (Room {room_number}) has been paid.\n\n"
                    f"This will permanently delete the booking from the system.\n"
                    f"Financial records will be lost.\n\n"
                    f"Are you absolutely sure you want to delete this paid booking?",
                    icon='warning'
                )
            else:
                response = messagebox.askyesno(
                    "Confirm Deletion", 
                    f"Are you sure you want to delete booking #{booking_id} for {guest_name} (Room {room_number})?",
                    icon='question'
                )
            
            if not response:
                return
            
            # Start transaction
            self.db_connection.start_transaction()
            
            # Check if booking exists and get details
            self.cursor.execute("""
                SELECT b.*, p.payment_id 
                FROM bookings b 
                LEFT JOIN payments p ON b.booking_id = p.booking_id 
                WHERE b.booking_id = %s
            """, (booking_id,))
            booking = self.cursor.fetchone()
            
            if not booking:
                messagebox.showerror("Error", "Booking not found")
                return
            
            # Delete related records in correct order to handle foreign key constraints
            
            # 1. First delete payment record if exists
            if booking.get('payment_id'):
                self.cursor.execute("DELETE FROM payments WHERE payment_id = %s", (booking['payment_id'],))
                print(f"Deleted payment record: {booking['payment_id']}")
            
            # 2. Update room status to available if booking was confirmed
            if booking['status'] == 'confirmed':
                self.cursor.execute("UPDATE rooms SET status = 'available' WHERE room_id = %s", (booking['room_id'],))
                print(f"Updated room {booking['room_id']} status to available")
            
            # 3. Finally delete the booking record
            self.cursor.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
            
            self.db_connection.commit()
            
            # Show success message
            messagebox.showinfo(
                "Success", 
                f"Booking #{booking_id} has been permanently deleted from the system.\n"
                f"Room {room_number} is now available for new bookings."
            )
            
            # Show notification
            self.system_tray.show_notification(
                "Booking Deleted",
                f"Booking #{booking_id} for {guest_name} has been removed",
                3000
            )
            
            # Refresh the views
            self.load_bookings()
            self.load_rooms()
            if self.user.get('is_admin'):
                self.load_payments()
                
        except Exception as e:
            self.db_connection.rollback()
            error_msg = f"Failed to delete booking: {str(e)}"
            messagebox.showerror("Error", error_msg)
            print(f"Delete booking error: {e}")
    
    def load_rooms(self):
        try:
            # Clear current items
            for item in self.rooms_tree.get_children():
                self.rooms_tree.delete(item)
            
            # Fetch rooms
            self.cursor.execute("SELECT * FROM rooms ORDER BY room_number")
            rooms = self.cursor.fetchall()
            
            # Add to treeview
            for room in rooms:
                self.rooms_tree.insert('', 'end', values=(
                    room['room_id'],
                    room['room_number'],
                    room['room_type'],
                    room['capacity'],
                    f"${room['price']:.2f}",
                    f"${room['monthly_rate']:.2f}",
                    room['status'].capitalize()
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load rooms: {str(e)}")
    
    def add_room(self):
        try:
            # Create a new window
            add_window = tk.Toplevel(self.root)
            add_window.title("Add New Room")
            add_window.geometry("400x400")
            
            # Room details form
            ttk.Label(add_window, text="Room Number:").grid(row=0, column=0, padx=10, pady=10, sticky='e')
            room_number_entry = ttk.Entry(add_window, font=self.subtitle_font)
            room_number_entry.grid(row=0, column=1, padx=10, pady=10)
            
            ttk.Label(add_window, text="Room Type:").grid(row=1, column=0, padx=10, pady=10, sticky='e')
            room_type_combobox = ttk.Combobox(add_window, values=["Shared Room", "Self-Contained Unit", "Single Room"], 
                                            font=self.subtitle_font)
            room_type_combobox.grid(row=1, column=1, padx=10, pady=10)
            
            ttk.Label(add_window, text="Capacity:").grid(row=2, column=0, padx=10, pady=10, sticky='e')
            capacity_entry = ttk.Entry(add_window, font=self.subtitle_font)
            capacity_entry.grid(row=2, column=1, padx=10, pady=10)
            
            ttk.Label(add_window, text="Price per Night:").grid(row=3, column=0, padx=10, pady=10, sticky='e')
            price_entry = ttk.Entry(add_window, font=self.subtitle_font)
            price_entry.grid(row=3, column=1, padx=10, pady=10)
            
            ttk.Label(add_window, text="Monthly Rate:").grid(row=4, column=0, padx=10, pady=10, sticky='e')
            monthly_rate_entry = ttk.Entry(add_window, font=self.subtitle_font)
            monthly_rate_entry.grid(row=4, column=1, padx=10, pady=10)
            
            # Submit button
            def submit():
                try:
                    room_number = room_number_entry.get().strip()
                    room_type = room_type_combobox.get().strip()
                    capacity = int(capacity_entry.get())
                    price = float(price_entry.get())
                    monthly_rate = float(monthly_rate_entry.get())
                    
                    if not room_number or not room_type:
                        raise ValueError("Room number and type are required")
                    
                    self.cursor.execute("""
                    INSERT INTO rooms (room_number, room_type, capacity, price, monthly_rate, status)
                    VALUES (%s, %s, %s, %s, %s, 'available')
                    """, (room_number, room_type, capacity, price, monthly_rate))
                    
                    self.db_connection.commit()
                    messagebox.showinfo("Success", "Room added successfully")
                    add_window.destroy()
                    self.load_rooms()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to add room: {str(e)}")
            
            ttk.Button(add_window, text="Add Room", command=submit, style='Accent.TButton').grid(row=5, column=0, columnspan=2, pady=20)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open add room window: {str(e)}")
    
    def edit_room(self):
        try:
            # Get selected room
            selection = self.rooms_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a room to edit")
                return
            
            item = self.rooms_tree.item(selection[0])
            room_id = item['values'][0]
            
            # Get room details
            self.cursor.execute("SELECT * FROM rooms WHERE room_id = %s", (room_id,))
            room = self.cursor.fetchone()
            
            if not room:
                messagebox.showerror("Error", "Room not found")
                return
            
            # Create edit window
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Edit Room")
            edit_window.geometry("400x400")
            
            # Room details form
            ttk.Label(edit_window, text="Room Number:").grid(row=0, column=0, padx=10, pady=10, sticky='e')
            room_number_entry = ttk.Entry(edit_window, font=self.subtitle_font)
            room_number_entry.insert(0, room['room_number'])
            room_number_entry.grid(row=0, column=1, padx=10, pady=10)
            
            ttk.Label(edit_window, text="Room Type:").grid(row=1, column=0, padx=10, pady=10, sticky='e')
            room_type_combobox = ttk.Combobox(edit_window, values=["Shared Room", "Self-Contained Unit", "Single Room"], 
                                            font=self.subtitle_font)
            room_type_combobox.set(room['room_type'])
            room_type_combobox.grid(row=1, column=1, padx=10, pady=10)
            
            ttk.Label(edit_window, text="Capacity:").grid(row=2, column=0, padx=10, pady=10, sticky='e')
            capacity_entry = ttk.Entry(edit_window, font=self.subtitle_font)
            capacity_entry.insert(0, str(room['capacity']))
            capacity_entry.grid(row=2, column=1, padx=10, pady=10)
            
            ttk.Label(edit_window, text="Price per Night:").grid(row=3, column=0, padx=10, pady=10, sticky='e')
            price_entry = ttk.Entry(edit_window, font=self.subtitle_font)
            price_entry.insert(0, str(room['price']))
            price_entry.grid(row=3, column=1, padx=10, pady=10)
            
            ttk.Label(edit_window, text="Monthly Rate:").grid(row=4, column=0, padx=10, pady=10, sticky='e')
            monthly_rate_entry = ttk.Entry(edit_window, font=self.subtitle_font)
            monthly_rate_entry.insert(0, str(room['monthly_rate']))
            monthly_rate_entry.grid(row=4, column=1, padx=10, pady=10)
            
            # Submit button
            def submit():
                try:
                    room_number = room_number_entry.get().strip()
                    room_type = room_type_combobox.get().strip()
                    capacity = int(capacity_entry.get())
                    price = float(price_entry.get())
                    monthly_rate = float(monthly_rate_entry.get())
                    
                    if not room_number or not room_type:
                        raise ValueError("Room number and type are required")
                    
                    self.cursor.execute("""
                    UPDATE rooms 
                    SET room_number = %s, room_type = %s, capacity = %s, price = %s, monthly_rate = %s
                    WHERE room_id = %s
                    """, (room_number, room_type, capacity, price, monthly_rate, room_id))
                    
                    self.db_connection.commit()
                    messagebox.showinfo("Success", "Room updated successfully")
                    edit_window.destroy()
                    self.load_rooms()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to update room: {str(e)}")
            
            ttk.Button(edit_window, text="Update Room", command=submit, style='Accent.TButton').grid(row=5, column=0, columnspan=2, pady=20)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open edit room window: {str(e)}")
    
    def delete_room(self):
        try:
            # Get selected room
            selection = self.rooms_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a room to delete")
                return
            
            item = self.rooms_tree.item(selection[0])
            room_id = item['values'][0]
            room_number = item['values'][1]
            
            # Confirm deletion
            if not messagebox.askyesno("Confirm", f"Are you sure you want to delete Room {room_number}?"):
                return
            
            # Check if room has active bookings
            self.cursor.execute("""
                SELECT COUNT(*) AS count
                FROM bookings
                WHERE room_id = %s AND status = 'confirmed'
            """, (room_id,))
            
            if self.cursor.fetchone()['count'] > 0:
                messagebox.showerror("Error", "Cannot delete room with active bookings")
                return
            
            # Delete room
            self.cursor.execute("DELETE FROM rooms WHERE room_id = %s", (room_id,))
            self.db_connection.commit()
            
            messagebox.showinfo("Success", "Room deleted successfully")
            self.load_rooms()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete room: {str(e)}")
            self.db_connection.rollback()
    
    def update_room_status(self):
        try:
            # Get selected room
            selection = self.rooms_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a room to update")
                return
            
            item = self.rooms_tree.item(selection[0])
            room_id = item['values'][0]
            current_status = item['values'][6].lower()
            
            # Create a new window
            status_window = tk.Toplevel(self.root)
            status_window.title("Update Room Status")
            status_window.geometry("300x200")
            
            # Status selection
            ttk.Label(status_window, text="New Status:").pack(padx=10, pady=10)
            status_var = tk.StringVar(value=current_status)
            ttk.Radiobutton(status_window, text="Available", variable=status_var, value="available").pack(anchor='w', padx=20)
            ttk.Radiobutton(status_window, text="Occupied", variable=status_var, value="occupied").pack(anchor='w', padx=20)
            ttk.Radiobutton(status_window, text="Maintenance", variable=status_var, value="maintenance").pack(anchor='w', padx=20)
            
            # Submit button
            def submit():
                try:
                    new_status = status_var.get()
                    self.cursor.execute("""
                    UPDATE rooms 
                    SET status = %s
                    WHERE room_id = %s
                    """, (new_status, room_id))
                    
                    self.db_connection.commit()
                    messagebox.showinfo("Success", "Room status updated")
                    status_window.destroy()
                    self.load_rooms()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to update room status: {str(e)}")
            
            ttk.Button(status_window, text="Update Status", command=submit, style='Accent.TButton').pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open status update window: {str(e)}")
    
    def load_payments(self):
        try:
            # Clear current items
            for item in self.payments_tree.get_children():
                self.payments_tree.delete(item)
            
            # Fetch payments
            query = """
            SELECT p.payment_id, p.booking_id, p.amount, p.method, p.status, p.created_at
            FROM payments p
            JOIN bookings b ON p.booking_id = b.booking_id
            """
            
            if not self.user.get('is_admin'):
                query += " WHERE b.user_id = %s"
                self.cursor.execute(query, (self.user['user_id'],))
            else:
                self.cursor.execute(query)
                
            payments = self.cursor.fetchall()
            
            # Add to treeview
            for payment in payments:
                self.payments_tree.insert('', 'end', values=(
                    payment['payment_id'],
                    payment['booking_id'],
                    f"${payment['amount']:.2f}",
                    payment['method'] or 'N/A',
                    payment['status'].capitalize(),
                    payment['created_at']
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load payments: {str(e)}")

    def mark_payment_paid(self):
        try:
            # Get selected payment
            selection = self.payments_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a payment to mark as paid")
                return
            
            item = self.payments_tree.item(selection[0])
            payment_id = item['values'][0]
            
            # Create payment method selection window
            method_window = tk.Toplevel(self.root)
            method_window.title("Select Payment Method")
            method_window.geometry("300x250")
            
            ttk.Label(method_window, text="Payment Method:").pack(pady=10)
            method_var = tk.StringVar(value="cash")
            
            ttk.Radiobutton(method_window, text="💵 Cash Payment", variable=method_var, value="cash").pack(anchor='w', padx=20)
            ttk.Radiobutton(method_window, text="💳 Credit/Debit Card", variable=method_var, value="credit_card").pack(anchor='w', padx=20)
            ttk.Radiobutton(method_window, text="🏦 Bank Transfer", variable=method_var, value="bank_transfer").pack(anchor='w', padx=20)
            ttk.Radiobutton(method_window, text="📱 M-Paisa", variable=method_var, value="mpaisa").pack(anchor='w', padx=20)
            
            def submit_method():
                try:
                    method = method_var.get()
                    
                    # Update payment status
                    self.cursor.execute("""
                    UPDATE payments 
                    SET status = 'paid', method = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE payment_id = %s
                    """, (method, payment_id))
                    
                    # Update booking payment status
                    self.cursor.execute("""
                    UPDATE bookings b
                    JOIN payments p ON b.booking_id = p.booking_id
                    SET b.payment_status = 'paid'
                    WHERE p.payment_id = %s
                    """, (payment_id,))
                    
                    self.db_connection.commit()
                    
                    # Send notification
                    notification_system.show_desktop_notification(
                        "Payment Updated",
                        f"Payment #{payment_id} marked as paid",
                        self.root
                    )
                 
                    # Get booking_id from the selected payment item
                    booking_id = item['values'][1]

                    # Send confirmation email if this completes the booking
                    self.send_admin_confirmation_email(booking_id)
                
                    messagebox.showinfo("Success", "Payment marked as paid")
                    method_window.destroy()
                    self.load_payments()
                    self.load_bookings()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to update payment: {str(e)}")
                    self.db_connection.rollback()
            
            ttk.Button(method_window, text="Confirm", command=submit_method, 
                      style='Accent.TButton').pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update payment: {str(e)}")
            self.db_connection.rollback()
    
    def mark_payment_pending(self):
        try:
            # Get selected payment
            selection = self.payments_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a payment to mark as pending")
                return
            
            item = self.payments_tree.item(selection[0])
            payment_id = item['values'][0]
            
            # Confirm action
            if not messagebox.askyesno("Confirm", "Are you sure you want to mark this payment as pending?"):
                return
            
            # Update payment status
            self.cursor.execute("""
            UPDATE payments 
            SET status = 'pending', updated_at = CURRENT_TIMESTAMP
            WHERE payment_id = %s
            """, (payment_id,))
            
            # Update booking payment status
            self.cursor.execute("""
            UPDATE bookings b
            JOIN payments p ON b.booking_id = p.booking_id
            SET b.payment_status = 'pending'
            WHERE p.payment_id = %s
            """, (payment_id,))
            
            self.db_connection.commit()
            messagebox.showinfo("Success", "Payment marked as pending")
            self.load_payments()
            self.load_bookings()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update payment: {str(e)}")
            self.db_connection.rollback()
    
    def refund_payment(self):
        try:
            # Get selected payment
            selection = self.payments_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a payment to refund")
                return
            
            item = self.payments_tree.item(selection[0])
            payment_id = item['values'][0]
            booking_id = item['values'][1]
            
            # Confirm action
            if not messagebox.askyesno("Confirm", "Are you sure you want to refund this payment?"):
                return
            
            # Update payment status
            self.cursor.execute("""
            UPDATE payments 
            SET status = 'refunded', updated_at = CURRENT_TIMESTAMP
            WHERE payment_id = %s
            """, (payment_id,))
            
            # Update booking payment status
            self.cursor.execute("""
            UPDATE bookings 
            SET payment_status = 'refunded'
            WHERE booking_id = %s
            """, (booking_id,))
            
            # Update room status if needed
            self.cursor.execute("""
            UPDATE rooms r
            JOIN bookings b ON r.room_id = b.room_id
            SET r.status = 'available'
            WHERE b.booking_id = %s
            """, (booking_id,))
            
            self.db_connection.commit()
            messagebox.showinfo("Success", "Payment refunded and room made available")
            self.load_payments()
            self.load_bookings()
            self.load_rooms()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refund payment: {str(e)}")
            self.db_connection.rollback()
    
    def make_payment(self):
        try:
            # Get selected booking
            selection = self.bookings_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a booking to pay for")
                return
            
            item = self.bookings_tree.item(selection[0])
            booking_id = item['values'][0]
            
            # Get payment details
            self.cursor.execute("""
            SELECT p.payment_id, p.amount, p.status
            FROM payments p
            WHERE p.booking_id = %s
            """, (booking_id,))
            payment = self.cursor.fetchone()
            
            if not payment:
                messagebox.showerror("Error", "Payment record not found")
                return
                
            if payment['status'] == 'paid':
                messagebox.showinfo("Info", "This booking is already paid")
                return
            
            # Create payment window
            payment_window = tk.Toplevel(self.root)
            payment_window.title(f"Payment for Booking #{booking_id}")
            payment_window.geometry("400x300")
            
            # Payment details
            ttk.Label(payment_window, text=f"Booking ID: {booking_id}", font=self.subtitle_font).pack(pady=10)
            ttk.Label(payment_window, text=f"Amount: ${payment['amount']:.2f}", font=self.subtitle_font).pack(pady=5)
            
            # Payment method
            ttk.Label(payment_window, text="Payment Method:").pack(pady=10)
            method_var = tk.StringVar(value="cash")
            
            ttk.Radiobutton(payment_window, text="💵 Cash", variable=method_var, value="cash").pack()
            ttk.Radiobutton(payment_window, text="💳 Credit Card", variable=method_var, value="credit_card").pack()
            ttk.Radiobutton(payment_window, text="🏦 Bank Transfer", variable=method_var, value="bank_transfer").pack()
            ttk.Radiobutton(payment_window, text="📱 M-Paisa", variable=method_var, value="mpaisa").pack()
            
            # Receipt upload for bank transfers
            receipt_frame = ttk.Frame(payment_window)
            receipt_frame.pack(pady=10, fill='x', padx=20)
            
            ttk.Label(receipt_frame, text="Receipt (for bank transfer/M-Paisa only):").pack(anchor='w')
            receipt_path = tk.StringVar()
            
            def browse_file():
                filename = filedialog.askopenfilename(
                    title="Select Receipt",
                    filetypes=[("Image files", "*.jpg *.jpeg *.png"), ("PDF files", "*.pdf"), ("All files", "*.*")]
                )
                if filename:
                    receipt_path.set(filename)
            
            ttk.Entry(receipt_frame, textvariable=receipt_path, state='readonly').pack(side='left', fill='x', expand=True, padx=(0, 5))
            ttk.Button(receipt_frame, text="Browse", command=browse_file).pack(side='right')
            
            # Submit button
            def submit_payment():
                try:
                    method = method_var.get()
                    receipt_file = receipt_path.get()
                    
                    # Validate digital payments require receipt
                    if method in ['bank_transfer', 'mpaisa'] and not receipt_file:
                        messagebox.showerror("Error", "Please upload a receipt for this payment method")
                        return
                    
                    # Handle receipt file upload
                    receipt_filename = None
                    if method in ['bank_transfer', 'mpaisa'] and receipt_file:
                        # Generate unique filename
                        file_ext = os.path.splitext(receipt_file)[1]
                        receipt_filename = f"receipt_{booking_id}_{int(time.time())}{file_ext}"
                        receipt_dest = os.path.join('static', 'uploads', 'receipts', receipt_filename)
                        
                        # Create directory if it doesn't exist
                        os.makedirs(os.path.dirname(receipt_dest), exist_ok=True)
                        
                        # Copy file
                        shutil.copy2(receipt_file, receipt_dest)
                    
                    # Update payment status
                    update_query = """
                    UPDATE payments 
                    SET status = 'paid', method = %s, receipt_filename = %s, updated_at = CURRENT_TIMESTAMP
                    WHERE payment_id = %s
                    """
                    self.cursor.execute(update_query, (method, receipt_filename, payment['payment_id']))
                    
                    # Update booking payment status
                    self.cursor.execute("""
                    UPDATE bookings 
                    SET payment_status = 'paid'
                    WHERE booking_id = %s
                    """, (booking_id,))
                    
                    self.db_connection.commit()
                    messagebox.showinfo("Success", "Payment successful!")
                    payment_window.destroy()
                    self.load_bookings()
                    self.load_payments()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Payment failed: {str(e)}")
                    self.db_connection.rollback()
            
            ttk.Button(payment_window, text="Submit Payment", command=submit_payment,
                      style='Accent.TButton').pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process payment: {str(e)}")
    
    def load_users(self):
        try:
            # Clear current items
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)
            
            # Fetch users
            self.cursor.execute("SELECT user_id, name, email, phone, is_admin FROM users ORDER BY name")
            users = self.cursor.fetchall()
            
            # Add to treeview
            for user in users:
                self.users_tree.insert('', 'end', values=(
                    user['user_id'],
                    user['name'],
                    user['email'],
                    user['phone'] or 'N/A',
                    'Yes' if user['is_admin'] else 'No'
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")
    
    def add_user(self):
        try:
            # Create a new window
            add_window = tk.Toplevel(self.root)
            add_window.title("Add New User")
            add_window.geometry("400x300")
            
            # User details form
            ttk.Label(add_window, text="Full Name:").grid(row=0, column=0, padx=10, pady=10, sticky='e')
            name_entry = ttk.Entry(add_window, font=self.subtitle_font)
            name_entry.grid(row=0, column=1, padx=10, pady=10)
            
            ttk.Label(add_window, text="Email:").grid(row=1, column=0, padx=10, pady=10, sticky='e')
            email_entry = ttk.Entry(add_window, font=self.subtitle_font)
            email_entry.grid(row=1, column=1, padx=10, pady=10)
            
            ttk.Label(add_window, text="Password:").grid(row=2, column=0, padx=10, pady=10, sticky='e')
            password_entry = ttk.Entry(add_window, font=self.subtitle_font, show="*")
            password_entry.grid(row=2, column=1, padx=10, pady=10)
            
            ttk.Label(add_window, text="Phone:").grid(row=3, column=0, padx=10, pady=10, sticky='e')
            phone_entry = ttk.Entry(add_window, font=self.subtitle_font)
            phone_entry.grid(row=3, column=1, padx=10, pady=10)
            
            ttk.Label(add_window, text="Admin:").grid(row=4, column=0, padx=10, pady=10, sticky='e')
            admin_var = tk.BooleanVar(value=False)
            ttk.Checkbutton(add_window, variable=admin_var).grid(row=4, column=1, padx=10, pady=10, sticky='w')
            
            # Submit button
            def submit():
                try:
                    name = name_entry.get().strip()
                    email = email_entry.get().strip().lower()
                    password = password_entry.get().strip()
                    phone = phone_entry.get().strip()
                    is_admin = admin_var.get()
                    
                    if not all([name, email, password]):
                        raise ValueError("Name, email and password are required")
                    
                    if len(password) < 8:
                        raise ValueError("Password must be at least 8 characters")
                    
                    # Check if email exists
                    self.cursor.execute("SELECT email FROM users WHERE email = %s", (email,))
                    if self.cursor.fetchone():
                        raise ValueError("Email already registered")
                    
                    hashed_password = generate_password_hash(password)
                    
                    # Insert new user
                    self.cursor.execute("""
                    INSERT INTO users (name, email, password, phone, is_admin)
                    VALUES (%s, %s, %s, %s, %s)
                    """, (name, email, hashed_password, phone or None, is_admin))
                    
                    self.db_connection.commit()
                    messagebox.showinfo("Success", "User added successfully")
                    add_window.destroy()
                    self.load_users()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to add user: {str(e)}")
            
            ttk.Button(add_window, text="Add User", command=submit, style='Accent.TButton').grid(row=5, column=0, columnspan=2, pady=20)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open add user window: {str(e)}")
    
    def edit_user(self):
        try:
            # Get selected user
            selection = self.users_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a user to edit")
                return
            
            item = self.users_tree.item(selection[0])
            user_id = item['values'][0]
            
            # Get user details
            self.cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
            user = self.cursor.fetchone()
            
            if not user:
                messagebox.showerror("Error", "User not found")
                return
            
            # Create edit window
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Edit User")
            edit_window.geometry("400x300")
            
            # User details form
            ttk.Label(edit_window, text="Full Name:").grid(row=0, column=0, padx=10, pady=10, sticky='e')
            name_entry = ttk.Entry(edit_window, font=self.subtitle_font)
            name_entry.insert(0, user['name'])
            name_entry.grid(row=0, column=1, padx=10, pady=10)
            
            ttk.Label(edit_window, text="Email:").grid(row=1, column=0, padx=10, pady=10, sticky='e')
            email_entry = ttk.Entry(edit_window, font=self.subtitle_font)
            email_entry.insert(0, user['email'])
            email_entry.grid(row=1, column=1, padx=10, pady=10)
            
            ttk.Label(edit_window, text="New Password (leave blank to keep current):").grid(row=2, column=0, padx=10, pady=10, sticky='e')
            password_entry = ttk.Entry(edit_window, font=self.subtitle_font, show="*")
            password_entry.grid(row=2, column=1, padx=10, pady=10)
            
            ttk.Label(edit_window, text="Phone:").grid(row=3, column=0, padx=10, pady=10, sticky='e')
            phone_entry = ttk.Entry(edit_window, font=self.subtitle_font)
            phone_entry.insert(0, user['phone'] or '')
            phone_entry.grid(row=3, column=1, padx=10, pady=10)
            
            ttk.Label(edit_window, text="Admin:").grid(row=4, column=0, padx=10, pady=10, sticky='e')
            admin_var = tk.BooleanVar(value=user['is_admin'])
            ttk.Checkbutton(edit_window, variable=admin_var).grid(row=4, column=1, padx=10, pady=10, sticky='w')
            
            # Submit button
            def submit():
                try:
                    name = name_entry.get().strip()
                    email = email_entry.get().strip().lower()
                    password = password_entry.get().strip()
                    phone = phone_entry.get().strip()
                    is_admin = admin_var.get()
                    
                    if not name or not email:
                        raise ValueError("Name and email are required")
                    
                    # Check if email exists for another user
                    self.cursor.execute("SELECT user_id FROM users WHERE email = %s AND user_id != %s", (email, user_id))
                    if self.cursor.fetchone():
                        raise ValueError("Email already in use by another user")
                    
                    # Prepare update query
                    if password:
                        hashed_password = generate_password_hash(password)
                        query = """
                        UPDATE users 
                        SET name = %s, email = %s, password = %s, phone = %s, is_admin = %s
                        WHERE user_id = %s
                        """
                        values = (name, email, hashed_password, phone or None, is_admin, user_id)
                    else:
                        query = """
                        UPDATE users 
                        SET name = %s, email = %s, phone = %s, is_admin = %s
                        WHERE user_id = %s
                        """
                        values = (name, email, phone or None, is_admin, user_id)
                    
                    self.cursor.execute(query, values)
                    self.db_connection.commit()
                    messagebox.showinfo("Success", "User updated successfully")
                    edit_window.destroy()
                    self.load_users()
                    
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to update user: {str(e)}")
            
            ttk.Button(edit_window, text="Update User", command=submit, style='Accent.TButton').grid(row=5, column=0, columnspan=2, pady=20)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open edit user window: {str(e)}")
    
    def toggle_admin(self):
        try:
            # Get selected user
            selection = self.users_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a user to toggle admin status")
                return
            
            item = self.users_tree.item(selection[0])
            user_id = item['values'][0]
            current_status = item['values'][4] == 'Yes'
            
            # Confirm action
            if not messagebox.askyesno("Confirm", f"Are you sure you want to {'remove' if current_status else 'grant'} admin privileges?"):
                return
            
            # Update user status
            self.cursor.execute("""
            UPDATE users 
            SET is_admin = %s
            WHERE user_id = %s
            """, (not current_status, user_id))
            
            self.db_connection.commit()
            messagebox.showinfo("Success", "User admin status updated")
            self.load_users()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update user: {str(e)}")
            self.db_connection.rollback()
    
    def delete_user(self):
        try:
            # Get selected user
            selection = self.users_tree.selection()
            if not selection:
                messagebox.showerror("Error", "Please select a user to delete")
                return
            
            item = self.users_tree.item(selection[0])
            user_id = item['values'][0]
            user_name = item['values'][1]
            
            # Confirm deletion
            if not messagebox.askyesno("Confirm", f"Are you sure you want to delete user {user_name}?"):
                return
                
            # Check if user has bookings
            self.cursor.execute("SELECT COUNT(*) AS count FROM bookings WHERE user_id = %s", (user_id,))
            if self.cursor.fetchone()['count'] > 0:
                messagebox.showerror("Error", "Cannot delete user with active bookings")
                return
            
            # Delete user
            self.cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
            self.db_connection.commit()
            
            messagebox.showinfo("Success", "User deleted successfully")
            self.load_users()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete user: {str(e)}")
            self.db_connection.rollback()
    
    def send_admin_confirmation_email(self, booking_id):
        """Send confirmation email when admin confirms/updates booking"""
        try:
            # Get booking details
            self.cursor.execute("""
                SELECT b.*, r.room_number, r.room_type, u.email, u.name as user_name
                FROM bookings b
                JOIN rooms r ON b.room_id = r.room_id
                JOIN users u ON b.user_id = u.user_id
                WHERE b.booking_id = %s
            """, (booking_id,))
            booking = self.cursor.fetchone()
            
            if booking and booking['email']:
                booking_details = {
                    'booking_id': booking_id,
                    'room_number': booking['room_number'],
                    'room_type': booking['room_type'],
                    'check_in': str(booking['check_in']),
                    'check_out': str(booking['check_out']),
                    'booking_type': booking.get('booking_type', 'daily'),
                    'total_amount': booking.get('amount', 0)
                }
                
                # Send confirmation email
                notification_system.send_booking_confirmation_email(
                    booking['email'],
                    booking['user_name'],
                    booking_details
                )
                
                # Show notification
                notification_system.show_desktop_notification(
                    "Confirmation Email Sent",
                    f"Booking confirmation sent to {booking['user_name']}",
                    self.root
                )
        except Exception as e:
            print(f"Failed to send admin confirmation email: {e}")
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            # Close database connection
            self.cursor.close()
            self.db_connection.close()
            
            # Destroy current window and show login window
            for widget in self.root.winfo_children():
                widget.destroy()
            
            def on_login_success(user):
                for widget in self.root.winfo_children():
                    widget.destroy()
                ModernBookingSystem(self.root, user)
            
            ModernLoginWindow(self.root, on_login_success)

# ======================
# Web Application
# ======================

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', os.urandom(24))

# Configure file upload settings
UPLOAD_FOLDER = 'static/uploads/receipts'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'loggedin' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# Admin required decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'loggedin' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login', next=request.url))
        if not session.get('is_admin'):
            flash('Admin privileges required', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    if 'loggedin' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        phone = request.form.get('phone', '').strip()
        
        # Validate inputs
        if not all([name, email, password, phone]):
            flash('Please fill out all fields', 'danger')
            return redirect(url_for('register'))
            
        if len(name) < 3:
            flash('Name must be at least 3 characters', 'danger')
            return redirect(url_for('register'))
            
        if not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            flash('Invalid email address', 'danger')
            return redirect(url_for('register'))
            
        if len(password) < 8:
            flash('Password must be at least 8 characters', 'danger')
            return redirect(url_for('register'))
            
        if not re.match(r'^\d{7,15}$', phone):
            flash('Phone number must be 7-15 digits', 'danger')
            return redirect(url_for('register'))
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Check if email exists
            cursor.execute('SELECT email FROM users WHERE email = %s', (email,))
            if cursor.fetchone():
                flash('Account already exists with this email', 'danger')
                return redirect(url_for('register'))
            
            hashed_password = generate_password_hash(password)
            
            # Insert new user
            cursor.execute('''
                INSERT INTO users (name, email, password, phone)
                VALUES (%s, %s, %s, %s)
            ''', (name, email, hashed_password, phone))
            
            conn.commit()
            
            # Get the new user ID
            cursor.execute('SELECT user_id FROM users WHERE email = %s', (email,))
            user = cursor.fetchone()
            
            if not user:
                flash('Registration failed', 'danger')
                return redirect(url_for('register'))
                
            # Set session and redirect
            session['loggedin'] = True
            session['user_id'] = user['user_id']
            session['name'] = name
            session['email'] = email
            
            flash('Registration successful!', 'success')
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            conn.rollback()
            flash('An error occurred during registration', 'danger')
            return redirect(url_for('register'))
        finally:
            cursor.close()
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'loggedin' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        
        if not email or not password:
            flash('Please provide both email and password', 'danger')
            return redirect(url_for('login'))
            
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            user = cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                session['loggedin'] = True
                session['user_id'] = user['user_id']
                session['name'] = user['name']
                session['email'] = user['email']
                flash('Login successful!', 'success')
                
                # Check if user is admin
                if user.get('is_admin'):
                    session['is_admin'] = True
                
                next_page = request.args.get('next')
                return redirect(next_page or url_for('dashboard'))
            else:
                flash('Invalid email or password!', 'danger')
        except Exception as e:
            flash('An error occurred during login', 'danger')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('''
            SELECT b.booking_id, r.room_number, r.room_type, b.check_in, b.check_out, 
                   b.booking_type, b.status, b.payment_status  -- Ensure booking_type is selected
            FROM bookings b
            JOIN rooms r ON b.room_id = r.room_id
            WHERE b.user_id = %s
            ORDER BY b.check_in DESC
        ''', (session['user_id'],))
        bookings = cursor.fetchall()
        
        # Get user details
        cursor.execute('SELECT name, email, phone FROM users WHERE user_id = %s', (session['user_id'],))
        user = cursor.fetchone()
        
        return render_template('dashboard.html', bookings=bookings, user=user)
    finally:
        cursor.close()
        conn.close()


@app.route('/check_availability', methods=['POST'])
@login_required
def check_availability():
    try:
        data = request.get_json()
        check_in = datetime.strptime(data['check_in'], '%Y-%m-%d').date()
        check_out = datetime.strptime(data['check_out'], '%Y-%m-%d').date()
        room_type = data['room_type']
        booking_type = data.get('booking_type', 'daily')  # Get booking type, default to daily
        
        if check_out <= check_in:
            return jsonify({'error': 'Check-out date must be after check-in date'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
            SELECT r.room_id, r.room_number, r.room_type, r.capacity, r.price, r.monthly_rate
            FROM rooms r
            WHERE r.status = 'available'
            AND r.room_type = %s
            AND r.room_id NOT IN (
                SELECT b.room_id
                FROM bookings b
                WHERE b.status = 'confirmed'
                AND (
                    (b.check_in < %s AND b.check_out > %s) OR
                    (b.check_in >= %s AND b.check_in < %s) OR
                    (b.check_out > %s AND b.check_out <= %s)
                )
            )
            """
            cursor.execute(query, (
                room_type,
                check_out, check_in,
                check_in, check_out,
                check_in, check_out
            ))
            available_rooms = cursor.fetchall()
            return jsonify(available_rooms)
        finally:
            cursor.close()
            conn.close()
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/book', methods=['POST'])
@login_required
def book():
    """Handle booking creation with proper booking type"""
    room_id = request.form.get('room_id')
    check_in = request.form.get('check_in')
    check_out = request.form.get('check_out')
    booking_type = request.form.get('booking_type', 'daily')  # Get booking type
    
    if not all([room_id, check_in, check_out]):
        flash('Missing required fields', 'danger')
        return redirect(url_for('dashboard'))
        
    try:
        check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        if check_out_date <= check_in_date:
            flash('Check-out date must be after check-in date', 'danger')
            return redirect(url_for('dashboard'))
            
    except ValueError:
        flash('Invalid date format', 'danger')
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check room availability
        cursor.execute("""
            SELECT r.room_id, r.price, r.monthly_rate, r.room_type, r.room_number
            FROM rooms r
            WHERE r.room_id = %s 
            AND r.status = 'available'
            AND r.room_id NOT IN (
                SELECT b.room_id
                FROM bookings b
                WHERE b.status = 'confirmed'
                AND (
                    (b.check_in < %s AND b.check_out > %s) OR
                    (b.check_in >= %s AND b.check_in < %s) OR
                    (b.check_out > %s AND b.check_out <= %s)
                )
            )
        """, (
            room_id,
            check_out_date, check_in_date,
            check_in_date, check_out_date,
            check_in_date, check_out_date
        ))
        room = cursor.fetchone()
        
        if not room:
            flash('Room no longer available', 'danger')
            return redirect(url_for('dashboard'))
        
        # Calculate total based on booking type
        if booking_type == 'monthly':
            # Calculate months difference
            months = (check_out_date.year - check_in_date.year) * 12 + (check_out_date.month - check_in_date.month)
            if check_out_date.day > check_in_date.day:
                months += 1
            total_price = months * room['monthly_rate']
        else:
            # Daily booking
            nights = (check_out_date - check_in_date).days
            total_price = nights * room['price']
        
        # Include booking_type in the INSERT statement
        cursor.execute("""
            INSERT INTO bookings (user_id, room_id, check_in, check_out, booking_type, status, payment_status)
            VALUES (%s, %s, %s, %s, %s, 'confirmed', 'pending')
        """, (session['user_id'], room_id, check_in_date, check_out_date, booking_type))
        booking_id = cursor.lastrowid
        
        # Create payment record
        cursor.execute("""
            INSERT INTO payments (booking_id, amount, status)
            VALUES (%s, %s, 'pending')
        """, (booking_id, total_price))
        
        conn.commit()
        
        # Send notification email if configured
        try:
            # Get user email
            cursor.execute("SELECT email, name FROM users WHERE user_id = %s", (session['user_id'],))
            user = cursor.fetchone()
            
            if user and notification_system.email_enabled:
                booking_details = {
                    'booking_id': booking_id,
                    'room_number': room['room_number'],
                    'room_type': room['room_type'],
                    'check_in': str(check_in_date),
                    'check_out': str(check_out_date),
                    'booking_type': booking_type,
                    'total_amount': total_price
                }
                
                # Send email in background thread
                email_thread = threading.Thread(
                    target=notification_system.send_booking_confirmation_email,
                    args=(user['email'], user['name'], booking_details),
                    daemon=True
                )
                email_thread.start()
        except Exception as e:
            print(f"Email notification error: {e}")
        
        flash(f'Booking confirmed for Room {room["room_number"]} ({room["room_type"]}) - {booking_type.title()} Rate', 'success')
        return redirect(url_for('dashboard'))
        
    except Exception as e:
        conn.rollback()
        flash('An error occurred during booking', 'danger')
        return redirect(url_for('dashboard'))
    finally:
        cursor.close()
        conn.close()
@app.route('/cancel_booking/<int:booking_id>', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Verify booking belongs to user (unless admin)
        if not session.get('is_admin'):
            cursor.execute('SELECT user_id FROM bookings WHERE booking_id = %s', (booking_id,))
            booking = cursor.fetchone()
            if not booking or booking['user_id'] != session['user_id']:
                flash('Booking not found or unauthorized', 'danger')
                return redirect(url_for('dashboard'))
        
        # Update booking status
        cursor.execute("""
        UPDATE bookings 
        SET status = 'cancelled'
        WHERE booking_id = %s
        """, (booking_id,))
        
        # Update room status if needed
        cursor.execute("""
        UPDATE rooms r
        JOIN bookings b ON r.room_id = b.room_id
        SET r.status = 'available'
        WHERE b.booking_id = %s AND b.status = 'cancelled'
        """, (booking_id,))
        
        conn.commit()
        flash('Booking cancelled', 'success')
        return redirect(url_for('dashboard'))
    except Exception as e:
        conn.rollback()
        flash('An error occurred while cancelling booking', 'danger')
        return redirect(url_for('dashboard'))
    finally:
        cursor.close()
        conn.close()

@app.route('/payment/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def payment(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Get booking details
        cursor.execute('''
            SELECT b.booking_id, r.room_number, r.room_type, b.check_in, b.check_out, 
                   b.booking_type, b.status, b.payment_status, p.amount, p.payment_id,
                   DATEDIFF(b.check_out, b.check_in) AS nights
            FROM bookings b
            JOIN rooms r ON b.room_id = r.room_id
            JOIN payments p ON b.booking_id = p.booking_id
            WHERE b.booking_id = %s AND b.user_id = %s
        ''', (booking_id, session['user_id']))
        booking = cursor.fetchone()
        
        if not booking:
            flash('Booking not found', 'danger')
            return redirect(url_for('dashboard'))
            
        if request.method == 'POST':
            payment_method = request.form.get('payment_method')
            
            if not payment_method:
                flash('Please select a payment method', 'danger')
                return redirect(url_for('payment', booking_id=booking_id))
            
            # Handle file upload for digital payments
            receipt_filename = None
            if payment_method in ['mpaisa', 'bank_transfer']:
                if 'receipt' not in request.files or request.files['receipt'].filename == '':
                    flash('Payment receipt is required for M-Paisa and Bank Transfer', 'danger')
                    return redirect(url_for('payment', booking_id=booking_id))
                
                receipt_file = request.files['receipt']
                
                # Validate file
                if receipt_file.content_length > 16 * 1024 * 1024:
                    flash('File size must be less than 16MB', 'danger')
                    return redirect(url_for('payment', booking_id=booking_id))
                
                # Generate unique filename
                file_ext = os.path.splitext(receipt_file.filename)[1]
                receipt_filename = f"receipt_{booking_id}_{int(time.time())}{file_ext}"
                
                # Save file
                receipt_path = os.path.join(app.config['UPLOAD_FOLDER'], receipt_filename)
                receipt_file.save(receipt_path)
            
            # Update payment status based on method
            if payment_method in ['mpaisa', 'bank_transfer']:
                payment_status = 'pending_verification'
                booking_status = 'pending_verification'
            else:  # cash
                payment_status = 'paid'
                booking_status = 'paid'
            
            # Update payment record
            cursor.execute('''
                UPDATE payments 
                SET status = %s, method = %s, receipt_filename = %s
                WHERE payment_id = %s
            ''', (payment_status, payment_method, receipt_filename, booking['payment_id']))
            
            # Update booking payment status
            cursor.execute('''
                UPDATE bookings 
                SET payment_status = %s
                WHERE booking_id = %s
            ''', (booking_status, booking_id))
            
            conn.commit()
            
            if payment_status == 'pending_verification':
                flash('Payment receipt uploaded! Your payment will be verified shortly.', 'success')
            else:
                flash('Payment successful!', 'success')
                
            return redirect(url_for('dashboard'))
        
        return render_template('payment.html', booking=booking)
    except Exception as e:
        conn.rollback()
        flash(f'An error occurred during payment processing: {str(e)}', 'danger')
        return redirect(url_for('dashboard'))
    finally:
        cursor.close()
        conn.close()
@app.route('/receipt/<filename>')
@login_required
def view_receipt(filename):
    # Security check to prevent directory traversal
    if '..' in filename or filename.startswith('/'):
        flash('Invalid file path', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check if user has permission to view this receipt
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('''
            SELECT p.*, b.user_id 
            FROM payments p
            JOIN bookings b ON p.booking_id = b.booking_id
            WHERE p.receipt_filename = %s
        ''', (filename,))
        payment = cursor.fetchone()
        
        if not payment:
            flash('Receipt not found', 'danger')
            return redirect(url_for('dashboard'))
            
        # Allow access if user owns the booking or is admin
        if payment['user_id'] != session['user_id'] and not session.get('is_admin'):
            flash('Access denied', 'danger')
            return redirect(url_for('dashboard'))
            
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    finally:
        cursor.close()
        conn.close()
        
@app.route('/user_notifications')
@login_required
def user_notifications():
    """Get notifications for the current user"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Get confirmed bookings that are ready for check-in
        cursor.execute('''
            SELECT b.booking_id, r.room_number, b.check_in, b.check_out, 
                   b.booking_type, p.status as payment_status, p.updated_at as payment_confirmed_at
            FROM bookings b
            JOIN rooms r ON b.room_id = r.room_id
            JOIN payments p ON b.booking_id = p.booking_id
            WHERE b.user_id = %s 
            AND b.status = 'confirmed'
            AND p.status = 'paid'
            AND b.check_in >= CURDATE()
            ORDER BY p.updated_at DESC
        ''', (session['user_id'],))
        
        notifications = cursor.fetchall()
        
        # Format notifications for display
        formatted_notifications = []
        for notification in notifications:
            days_until_checkin = (notification['check_in'] - date.today()).days
            
            if days_until_checkin <= 1:
                status = "ready"
                message = f"Room {notification['room_number']} is ready for check-in!"
            else:
                status = "confirmed"
                message = f"Booking confirmed for Room {notification['room_number']}"
            
            formatted_notifications.append({
                'booking_id': notification['booking_id'],
                'room_number': notification['room_number'],
                'check_in': notification['check_in'].strftime('%Y-%m-%d'),
                'check_out': notification['check_out'].strftime('%Y-%m-%d'),
                'booking_type': notification['booking_type'],
                'message': message,
                'status': status,
                'confirmed_at': notification['payment_confirmed_at'].strftime('%b %d, %Y %H:%M'),
                'days_until_checkin': days_until_checkin
            })
        
        return jsonify(formatted_notifications)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/mark_notification_read/<int:booking_id>', methods=['POST'])
@login_required
def mark_notification_read(booking_id):
    """Mark a notification as read"""
    # In a real implementation, you might want to store read status in the database
    # For now, we'll just return success
    return jsonify({'success': True})

@app.route('/admin/rooms')
@admin_required
def admin_rooms():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT * FROM rooms ORDER BY room_number')
        rooms = cursor.fetchall()
        return render_template('admin_rooms.html', rooms=rooms)
    finally:
        cursor.close()
        conn.close()

@app.route('/admin/add_room', methods=['GET', 'POST'])
@admin_required
def admin_add_room():
    if request.method == 'POST':
        room_number = request.form.get('room_number', '').strip()
        room_type = request.form.get('room_type', '').strip()
        capacity = request.form.get('capacity', '').strip()
        price = request.form.get('price', '').strip()
        
        if not all([room_number, room_type, capacity, price]):
            flash('Please fill all fields', 'danger')
            return redirect(url_for('admin_add_room'))
            
        try:
            capacity = int(capacity)
            price = float(price)
        except ValueError:
            flash('Invalid capacity or price', 'danger')
            return redirect(url_for('admin_add_room'))
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute('''
                INSERT INTO rooms (room_number, room_type, capacity, price, status)
                VALUES (%s, %s, %s, %s, 'available')
            ''', (room_number, room_type, capacity, price))
            
            conn.commit()
            flash('Room added successfully', 'success')
            return redirect(url_for('admin_rooms'))
        except Exception as e:
            conn.rollback()
            flash('Failed to add room', 'danger')
            return redirect(url_for('admin_add_room'))
        finally:
            cursor.close()
            conn.close()
    
    return render_template('admin_add_room.html')

@app.route('/admin/edit_room/<int:room_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_room(room_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT * FROM rooms WHERE room_id = %s', (room_id,))
        room = cursor.fetchone()
        
        if not room:
            flash('Room not found', 'danger')
            return redirect(url_for('admin_rooms'))
            
        if request.method == 'POST':
            room_number = request.form.get('room_number', '').strip()
            room_type = request.form.get('room_type', '').strip()
            capacity = request.form.get('capacity', '').strip()
            price = request.form.get('price', '').strip()
            status = request.form.get('status', '').strip()
            
            if not all([room_number, room_type, capacity, price, status]):
                flash('Please fill all fields', 'danger')
                return redirect(url_for('admin_edit_room', room_id=room_id))
                
            try:
                capacity = int(capacity)
                price = float(price)
            except ValueError:
                flash('Invalid capacity or price', 'danger')
                return redirect(url_for('admin_edit_room', room_id=room_id))
            
            try:
                cursor.execute('''
                    UPDATE rooms 
                    SET room_number = %s, room_type = %s, capacity = %s, 
                        price = %s, status = %s
                    WHERE room_id = %s
                ''', (room_number, room_type, capacity, price, status, room_id))
                
                conn.commit()
                flash('Room updated successfully', 'success')
                return redirect(url_for('admin_rooms'))
            except Exception as e:
                conn.rollback()
                flash('Failed to update room', 'danger')
                return redirect(url_for('admin_edit_room', room_id=room_id))
        
        return render_template('admin_edit_room.html', room=room)
    finally:
        cursor.close()
        conn.close()

@app.route('/admin/payments')
@admin_required
def admin_payments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('''
            SELECT p.*, b.booking_id, r.room_number, u.name as user_name
            FROM payments p
            JOIN bookings b ON p.booking_id = b.booking_id
            JOIN rooms r ON b.room_id = r.room_id
            JOIN users u ON b.user_id = u.user_id
            ORDER BY p.created_at DESC
        ''')
        payments = cursor.fetchall()
        return render_template('admin_payments.html', payments=payments)
    finally:
        cursor.close()
        conn.close()
        
@app.route('/admin/verify_payment/<int:payment_id>', methods=['POST'])
@admin_required
def verify_payment(payment_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Get payment details
        cursor.execute('''
            SELECT p.*, b.booking_id, b.user_id
            FROM payments p
            JOIN bookings b ON p.booking_id = b.booking_id
            WHERE p.payment_id = %s
        ''', (payment_id,))
        payment = cursor.fetchone()
        
        if not payment:
            flash('Payment not found', 'danger')
            return redirect(url_for('admin_payments'))
            
        # Verify the payment
        cursor.execute('''
            UPDATE payments 
            SET status = 'paid'
            WHERE payment_id = %s
        ''', (payment_id,))
        
        # Update booking payment status
        cursor.execute('''
            UPDATE bookings 
            SET payment_status = 'paid'
            WHERE booking_id = %s
        ''', (payment['booking_id'],))
        
        conn.commit()
        flash('Payment verified successfully', 'success')
        return redirect(url_for('admin_payments'))
    except Exception as e:
        conn.rollback()
        flash(f'Failed to verify payment: {str(e)}', 'danger')
        return redirect(url_for('admin_payments'))
    finally:
        cursor.close()
        conn.close()

@app.route('/admin/users')
@admin_required
def admin_users():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute('SELECT user_id, name, email, phone, is_admin FROM users ORDER BY name')
        users = cursor.fetchall()
        return render_template('admin_users.html', users=users)
    finally:
        cursor.close()
        conn.close()

@app.route('/admin/toggle_admin/<int:user_id>', methods=['POST'])
@admin_required
def admin_toggle_admin(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Get current status
        cursor.execute('SELECT is_admin FROM users WHERE user_id = %s', (user_id,))
        user = cursor.fetchone()
        
        if not user:
            flash('User not found', 'danger')
            return redirect(url_for('admin_users'))
        
        # Toggle admin status
        new_status = not user['is_admin']
        cursor.execute('''
            UPDATE users 
            SET is_admin = %s
            WHERE user_id = %s
        ''', (new_status, user_id))
        
        conn.commit()
        flash('User admin status updated', 'success')
        return redirect(url_for('admin_users'))
    except Exception as e:
        conn.rollback()
        flash('Failed to update user', 'danger')
        return redirect(url_for('admin_users'))
    finally:
        cursor.close()
        conn.close()
@app.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    """Update user profile information"""
    data = request.get_json()
    
    name = data.get('name', '').strip()
    email = data.get('email', '').strip().lower()
    phone = data.get('phone', '').strip()
    password = data.get('password')
    
    # Validation
    if not name or not email:
        return jsonify({'error': 'Name and email are required'}), 400
    
    if not re.match(r'[^@]+@[^@]+\.[^@]+', email):
        return jsonify({'error': 'Invalid email address'}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check if email is already taken by another user
        cursor.execute('SELECT user_id FROM users WHERE email = %s AND user_id != %s', 
                      (email, session['user_id']))
        if cursor.fetchone():
            return jsonify({'error': 'Email already in use by another account'}), 400
        
        # Update user information
        if password:
            # Validate password length
            if len(password) < 8:
                return jsonify({'error': 'Password must be at least 8 characters long'}), 400
            
            hashed_password = generate_password_hash(password)
            cursor.execute('''
                UPDATE users 
                SET name = %s, email = %s, phone = %s, password = %s, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = %s
            ''', (name, email, phone or None, hashed_password, session['user_id']))
        else:
            cursor.execute('''
                UPDATE users 
                SET name = %s, email = %s, phone = %s, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = %s
            ''', (name, email, phone or None, session['user_id']))
        
        conn.commit()
        
        # Update session data
        session['name'] = name
        session['email'] = email
        
        return jsonify({
            'success': 'Profile updated successfully',
            'user': {
                'name': name,
                'email': email,
                'phone': phone
            }
        })
        
    except Exception as e:
        conn.rollback()
        return jsonify({'error': f'Failed to update profile: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/booking_details/<int:booking_id>')
@login_required
def booking_details(booking_id):
    """Get detailed booking information"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Get booking details with payment information
        cursor.execute('''
            SELECT 
                b.booking_id, b.check_in, b.check_out, b.booking_type, 
                b.status, b.payment_status, b.created_at, b.updated_at,
                r.room_number, r.room_type, r.price,
                p.amount, p.method as payment_method, p.status as payment_status_detail,
                u.name as user_name, u.email as user_email
            FROM bookings b
            JOIN rooms r ON b.room_id = r.room_id
            LEFT JOIN payments p ON b.booking_id = p.booking_id
            JOIN users u ON b.user_id = u.user_id
            WHERE b.booking_id = %s AND (b.user_id = %s OR %s = TRUE)
        ''', (booking_id, session['user_id'], session.get('is_admin', False)))
        
        booking = cursor.fetchone()
        
        if not booking:
            return jsonify({'error': 'Booking not found or access denied'}), 404
        
        return jsonify(booking)
        
    except Exception as e:
        return jsonify({'error': f'Failed to fetch booking details: {str(e)}'}), 500
    finally:
        cursor.close()
        conn.close()

# ======================
# Main Application
# ======================

def run_gui():
    root = tk.Tk()
    
    def on_login_success(user):
        for widget in root.winfo_children():
            widget.destroy()
        ModernBookingSystem(root, user)
    
    ModernLoginWindow(root, on_login_success)
    root.mainloop()

def run_web():
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    if os.getenv('FLASK_ENV') == 'production':
        from waitress import serve
        serve(app, host="0.0.0.0", port=5000)
    else:
        app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)

if __name__ == "__main__":
    # Initialize database
    initialize_database()
    
    # Determine run mode
    run_mode = os.getenv('RUN_MODE', 'both')  # Default to both
    
    if run_mode == 'gui':
        run_gui()
    elif run_mode == 'web':
        run_web()
    else:
        # Run both in separate threads
        gui_thread = threading.Thread(target=run_gui, daemon=True)
        gui_thread.start()
        run_web()