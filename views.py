import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime

class ActivityForm(tk.Frame):
    def __init__(self, master, save_callback, activity_data=None, colors=None):
        super().__init__(master)
        self.save_callback = save_callback
        self.activity_data = activity_data
        self.colors = colors or {
            'primary': '#3498db',
            'secondary': '#2ecc71',
            'dark': '#2c3e50',
            'light': '#ecf0f1',
            'white': '#ffffff',
            'text': '#2c3e50'
        }

        # Exercise types
        self.exercise_types = ['Running', 'Cycling', 'Swimming', 'Walking', 'Gym']

        # Configure styles
        self.style = ttk.Style()
        self.style.configure('Form.TLabel', 
                           font=('Helvetica', 11),
                           padding=8,
                           foreground=self.colors['text'])
        self.style.configure('Form.TEntry',
                           padding=8,
                           font=('Helvetica', 10))
        self.style.configure('Form.TButton',
                           font=('Helvetica', 11),
                           padding=10)
        self.style.configure('Action.TButton',
                           font=('Helvetica', 11),
                           padding=10,
                           background=self.colors['primary'],
                           foreground=self.colors['white'])


        self.create_widgets()
        if activity_data:
            self.populate_form()

    def create_widgets(self):
        # Create main frame
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Create canvas and scrollbar
        canvas = tk.Canvas(main_frame, bg=self.colors['light'])
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)

        # Create a frame inside canvas for content
        scroll_frame = ttk.Frame(canvas)

        # Configure canvas scrolling
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=380)
        canvas.configure(yscrollcommand=scrollbar.set)

        # Pack scrollbar and canvas
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        # Main container with padding and background
        main_container = ttk.Frame(scroll_frame, padding="20 20 20 20")
        main_container.pack(fill=tk.BOTH, expand=True)

        # Enable mousewheel scrolling
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        # Title with enhanced styling
        title = ttk.Label(main_container, 
                         text="Activity Details",
                         font=('Helvetica', 16, 'bold'),
                         foreground=self.colors['dark'])
        title.pack(pady=(0, 25))

        # Form fields container
        form_container = ttk.Frame(main_container)
        form_container.pack(fill=tk.BOTH, expand=True)

        # Create form fields with consistent styling
        self._create_form_field(form_container, "Date:", "date")
        self._create_form_field(form_container, "Exercise Type:", "exercise_type")
        self._create_form_field(form_container, "Duration (minutes):", "duration")
        self._create_form_field(form_container, "Distance (km):", "distance")
        self._create_form_field(form_container, "Calories:", "calories")
        self._create_form_field(form_container, "Notes:", "notes", is_text=True)

        # Buttons with improved styling
        button_frame = ttk.Frame(main_container)
        button_frame.pack(fill=tk.X, pady=(25, 0))

        # Save button with primary color and prominent styling
        save_btn = ttk.Button(button_frame, 
                            text="✓ Save Activity",
                            style='Action.TButton',
                            command=self.save)
        save_btn.pack(side=tk.RIGHT, padx=5)

        # Cancel button with secondary styling
        cancel_btn = ttk.Button(button_frame,
                              text="Cancel",
                              style='Form.TButton',
                              command=self.master.destroy)
        cancel_btn.pack(side=tk.RIGHT, padx=5)

    def _create_form_field(self, container, label_text, field_type, is_text=False):
        frame = ttk.Frame(container)
        frame.pack(fill=tk.X, pady=5)

        ttk.Label(frame, text=label_text, style='Form.TLabel').pack(anchor=tk.W)

        if field_type == "date":
            self.date_entry = DateEntry(frame, width=20,
                                      background=self.colors['primary'],
                                      foreground=self.colors['white'],
                                      borderwidth=0,
                                      font=('Helvetica', 10),
                                      date_pattern='yyyy-mm-dd')
            self.date_entry.pack(fill=tk.X, pady=(5, 0))
        elif field_type == "exercise_type":
            self.exercise_type = ttk.Combobox(frame, values=self.exercise_types, 
                                            width=20, font=('Helvetica', 10))
            self.exercise_type.set(self.exercise_types[0])
            self.exercise_type.pack(fill=tk.X, pady=(5, 0))
        elif field_type == "notes" and is_text:
            self.notes = tk.Text(frame, height=4, width=30, 
                               font=('Helvetica', 10),
                               bg=self.colors['white'])
            self.notes.pack(fill=tk.X, pady=(5, 0))
        else:
            entry = ttk.Entry(frame, width=20, style='Form.TEntry')
            entry.pack(fill=tk.X, pady=(5, 0))
            if field_type == "duration":
                self.duration = entry
                entry.insert(0, "30")
            elif field_type == "distance":
                self.distance = entry
            elif field_type == "calories":
                self.calories = entry

    def validate_inputs(self):
        # Basic validation
        if not self.duration.get().strip():
            messagebox.showerror("Error", "Please enter a duration")
            return False

        try:
            duration = int(self.duration.get())
            if duration <= 0:
                messagebox.showerror("Error", "Duration must be positive")
                return False
        except ValueError:
            messagebox.showerror("Error", "Duration must be a number")
            return False

        # Optional field validation
        if self.distance.get().strip():
            try:
                distance = float(self.distance.get())
                if distance < 0:
                    messagebox.showerror("Error", "Distance must be positive")
                    return False
            except ValueError:
                messagebox.showerror("Error", "Distance must be a number")
                return False

        if self.calories.get().strip():
            try:
                calories = int(self.calories.get())
                if calories < 0:
                    messagebox.showerror("Error", "Calories must be positive")
                    return False
            except ValueError:
                messagebox.showerror("Error", "Calories must be a number")
                return False

        return True

    def save(self):
        try:
            if not self.validate_inputs():
                return

            data = {
                'date': self.date_entry.get_date().strftime('%Y-%m-%d'),
                'exercise_type': self.exercise_type.get(),
                'duration': int(self.duration.get()),
                'distance': float(self.distance.get()) if self.distance.get().strip() else None,
                'calories': int(self.calories.get()) if self.calories.get().strip() else None,
                'notes': self.notes.get('1.0', tk.END).strip()
            }

            if self.activity_data:
                data['id'] = self.activity_data[0]

            self.save_callback(data)
            self.master.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")

    def populate_form(self):
        if not self.activity_data:
            return

        try:
            self.date_entry.set_date(datetime.strptime(self.activity_data[1], '%Y-%m-%d'))
            self.exercise_type.set(self.activity_data[2])
            self.duration.delete(0, tk.END)
            self.duration.insert(0, str(self.activity_data[3]))

            if self.activity_data[4]:
                self.distance.insert(0, str(self.activity_data[4]))
            if self.activity_data[5]:
                self.calories.insert(0, str(self.activity_data[5]))
            if self.activity_data[6]:
                self.notes.insert('1.0', self.activity_data[6])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load activity data: {str(e)}")

class ActivityList(tk.Frame):
    def __init__(self, master, activities, edit_callback, delete_callback, colors):
        super().__init__(master)
        self.edit_callback = edit_callback
        self.delete_callback = delete_callback
        self.colors = colors

        # Configure style
        self.style = ttk.Style()
        self.style.configure('Custom.Treeview',
                           background=self.colors['white'],
                           fieldbackground=self.colors['white'],
                           font=('Helvetica', 10))
        self.style.configure('Custom.Treeview.Heading',
                           font=('Helvetica', 11, 'bold'),
                           padding=8)
        self.style.configure('DeleteButton.TButton',
                           padding=8,
                           font=('Helvetica', 10))

        self.create_widgets()
        self.update_activities(activities)

    def create_widgets(self):
        # Create main container
        main_container = ttk.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True)

        # Create button frame at the top
        button_frame = ttk.Frame(main_container)
        button_frame.pack(fill=tk.X, padx=5, pady=5)

        # Add Delete button with icon
        self.delete_btn = ttk.Button(button_frame,
                                   text="🗑️ Delete Selected",
                                   style='DeleteButton.TButton',
                                   command=self.delete_selected)
        self.delete_btn.pack(side=tk.RIGHT, padx=5)

        # Create Treeview container
        tree_container = ttk.Frame(main_container)
        tree_container.pack(fill=tk.BOTH, expand=True)

        # Create Treeview with improved styling
        columns = ('Date', 'Exercise Type', 'Duration', 'Distance', 'Calories', 'Notes')
        self.tree = ttk.Treeview(tree_container, columns=columns, show='headings',
                                style='Custom.Treeview')

        # Configure column headings with better styling
        for col in columns:
            self.tree.heading(col, text=col, anchor='w')
            self.tree.column(col, width=100, anchor='w')

        # Add scrollbar with custom styling
        scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Pack widgets
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind events
        self.tree.bind('<Double-1>', self.on_double_click)
        self.tree.bind('<Delete>', self.on_delete)

        # Configure tag colors for alternating rows
        self.tree.tag_configure('oddrow', background=self.colors['light'])
        self.tree.tag_configure('evenrow', background=self.colors['white'])

    def delete_selected(self):
        if not self.tree.selection():
            messagebox.showwarning("Warning", "Please select an activity to delete")
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this activity?"):
            item = self.tree.selection()[0]
            activity_id = self.tree.item(item)['tags'][0]
            self.delete_callback(activity_id)

    def update_activities(self, activities):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Insert new items
        for i, activity in enumerate(activities):
            values = (
                activity[1],  # date
                activity[2],  # exercise_type
                f"{activity[3]} min",  # duration
                f"{activity[4]} km" if activity[4] else "-",  # distance
                activity[5] if activity[5] else "-",  # calories
                activity[6] if activity[6] else "-"  # notes
            )
            tag = 'oddrow' if i % 2 != 0 else 'evenrow'
            self.tree.insert('', tk.END, values=values, tags=(activity[0], tag))

    def on_double_click(self, event):
        item = self.tree.selection()[0]
        activity_id = self.tree.item(item)['tags'][0]
        self.edit_callback(activity_id)

    def on_delete(self, event):
        self.delete_selected()