import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from views import ActivityForm, ActivityList
from charts import Charts
from datetime import datetime, timedelta
from tkcalendar import DateEntry


class SportsJournal:
    def __init__(self, root):
        self.root = root
        self.root.title("Sports Journal")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)  

        self.style = ttk.Style()
        self.style.theme_use('clam')

        self.colors = {
            'white': '#FFFFFF',
            'black': '#000000',
            'green': '#1DB954',
            'light': '#f0f0f0', 
            'dark': '#333333',
            'text_light': '#D3D3D3', 
            'primary': '#1DB954',  
            'secondary': '#1E1E1E', 
            'background': '#121212', 
            'text': '#B3B3B3',  
            'highlight': '#ffffff',  
            'button_text': '#ffffff', 
            'input_background': '#333333',  
            'border_color': '#444444',  
        }

        self.style.configure('Main.TFrame', background=self.colors['background'])
        self.style.configure('Header.TFrame', background=self.colors['secondary'])
        self.style.configure('Header.TLabel', 
                           background=self.colors['secondary'],
                           foreground=self.colors['highlight'],
                           font=('Helvetica', 18, 'bold'))

        self.style.configure('Action.TButton',
                           font=('Helvetica', 12),
                           padding=12,
                           background=self.colors['primary'],
                           relief="flat",  # Flat button for modern look
                           foreground=self.colors['button_text'])
        self.style.map('Action.TButton', background=[('active', '#1DB954')])

        self.style.configure('Filter.TButton',
                           font=('Helvetica', 10),
                           padding=8,
                           background=self.colors['primary'],
                           relief="flat",  # Flat button
                           foreground=self.colors['button_text'])
        self.style.map('Filter.TButton', background=[('active', self.colors['primary'])])

        self.style.configure('Section.TLabel',
                           font=('Helvetica', 14, 'bold'),
                           foreground=self.colors['highlight'])

        self.style.configure('TEntry',
                           background=self.colors['input_background'],
                           foreground=self.colors['highlight'],
                           font=('Helvetica', 12),
                           fieldbackground=self.colors['input_background'])

        self.db = Database()
        self.create_main_interface()
        
        self.start_date.set_date(datetime.now() - timedelta(days=365))  # Show last year by default
        self.end_date.set_date(datetime.now() + timedelta(days=1))  # Include today
        self.exercise_filter.set('All')  # Show all exercise types
        
        self.load_activities()

    def create_main_interface(self):
        # Header
        header = ttk.Frame(self.root, style='Header.TFrame')
        header.pack(fill=tk.X, padx=0, pady=0)

        title = ttk.Label(header, text="Sports Activity Journal", 
                         style='Header.TLabel')
        title.pack(side=tk.LEFT, padx=25, pady=20)

        # Main container with a modern split layout
        self.main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # Left panel with activity management
        left_panel = ttk.Frame(self.main_container, style='Main.TFrame')
        self.main_container.add(left_panel, weight=2)

        # Right panel with charts
        right_panel = ttk.Frame(self.main_container, style='Main.TFrame')
        self.main_container.add(right_panel, weight=1)

        # Controls in left panel
        controls_frame = ttk.LabelFrame(left_panel, text="Activity Management", 
                                      padding=15,
                                      style='Main.TLabelframe')
        controls_frame.pack(fill=tk.X, padx=8, pady=8)

        # Add activity button with modern button design
        ttk.Button(controls_frame, 
                  text="➕ Add Activity", 
                  style='Action.TButton',
                  command=self.show_activity_form).pack(side=tk.LEFT, padx=8)

        # Filter controls section
        filter_frame = ttk.LabelFrame(controls_frame, text="Filters", 
                                    padding=12,
                                    style='Main.TLabelframe')
        filter_frame.pack(side=tk.LEFT, padx=8, fill=tk.X, expand=True)

        # Date range picker
        date_frame = ttk.Frame(filter_frame)
        date_frame.pack(fill=tk.X, expand=True)

        ttk.Label(date_frame, text="From:", style='Section.TLabel').pack(side=tk.LEFT, padx=8)
        self.start_date = DateEntry(date_frame, width=12, 
                                  background=self.colors['primary'],
                                  foreground=self.colors['highlight'],
                                  borderwidth=0,
                                  date_pattern='yyyy-mm-dd')
        self.start_date.pack(side=tk.LEFT, padx=8)

        ttk.Label(date_frame, text="To:", style='Section.TLabel').pack(side=tk.LEFT, padx=8)
        self.end_date = DateEntry(date_frame, width=12,
                                background=self.colors['primary'],
                                foreground=self.colors['highlight'],
                                borderwidth=0,
                                date_pattern='yyyy-mm-dd')
        self.end_date.pack(side=tk.LEFT, padx=8)

        # Exercise type filter dropdown
        exercise_frame = ttk.Frame(filter_frame)
        exercise_frame.pack(fill=tk.X, expand=True, pady=8)

        ttk.Label(exercise_frame, text="Exercise:", style='Section.TLabel').pack(side=tk.LEFT, padx=8)
        self.exercise_filter = ttk.Combobox(exercise_frame, width=15,
                                          font=('Helvetica', 10))
        self.exercise_filter['values'] = ['All', 'Running', 'Cycling', 'Swimming', 'Walking', 'Gym']
        self.exercise_filter.set('All')
        self.exercise_filter.pack(side=tk.LEFT, padx=8)

        # Apply filter button
        ttk.Button(exercise_frame, 
                  text="🔍 Apply Filter",
                  style='Filter.TButton',
                  command=self.apply_filters).pack(side=tk.LEFT, padx=8)

        # Activity list section
        activities_frame = ttk.LabelFrame(left_panel, text="Activities", 
                                        padding=15,
                                        style='Main.TLabelframe')
        activities_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.activity_list = ActivityList(activities_frame, [], 
                                        self.edit_activity, 
                                        self.delete_activity,
                                        self.colors)
        self.activity_list.pack(fill=tk.BOTH, expand=True)

        # Charts section
        charts_frame = ttk.LabelFrame(right_panel, text="Statistics", 
                                    padding=15,
                                    style='Main.TLabelframe')
        charts_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Chart controls
        chart_controls = ttk.Frame(charts_frame)
        chart_controls.pack(fill=tk.X, padx=8, pady=8)

        ttk.Label(chart_controls, text="Show:", style='Section.TLabel').pack(side=tk.LEFT, padx=8)
        self.chart_metric = ttk.Combobox(chart_controls, width=15,
                                       font=('Helvetica', 10))
        self.chart_metric['values'] = ['Duration (min)', 'Distance (km)', 'Calories']
        self.chart_metric.set('Duration (min)')
        self.chart_metric.pack(side=tk.LEFT, padx=8)
        self.chart_metric.bind('<<ComboboxSelected>>', lambda e: self.update_chart())

        # Initialize charts with colors
        self.charts = Charts(charts_frame, self.colors)

    def show_activity_form(self, activity_data=None):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Activity" if not activity_data else "Edit Activity")
        dialog.geometry("400x600")
        dialog.transient(self.root)
        dialog.grab_set()

        # Create the form with colors and callback
        form = ActivityForm(dialog, self.save_activity, activity_data, self.colors)
        form.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def save_activity(self, data):
        try:
            if 'id' in data:
                self.db.update_activity(
                    data['id'], data['date'], data['exercise_type'],
                    data['duration'], data['distance'], data['calories'], data['notes']
                )
            else:
                self.db.add_activity(
                    data['date'], data['exercise_type'],
                    data['duration'], data['distance'], data['calories'], data['notes']
                )
            self.load_activities()
            messagebox.showinfo("Success", "Activity saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save activity: {str(e)}")

    def edit_activity(self, activity_id):
        activities = self.db.get_filtered_activities()
        activity = next((a for a in activities if a[0] == activity_id), None)
        if activity:
            self.show_activity_form(activity)

    def delete_activity(self, activity_id):
        try:
            self.db.delete_activity(activity_id)
            self.load_activities()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete activity: {str(e)}")

    def apply_filters(self):
        self.load_activities()

    def load_activities(self):
        start_date = self.start_date.get_date().strftime('%Y-%m-%d')
        end_date = self.end_date.get_date().strftime('%Y-%m-%d')
        exercise_type = None if self.exercise_filter.get() == 'All' else self.exercise_filter.get()

        activities = self.db.get_filtered_activities(start_date, end_date, exercise_type)
        self.activity_list.update_activities(activities)
        self.update_chart(activities)

    def update_chart(self, activities=None):
        if activities is None:
            start_date = self.start_date.get_date().strftime('%Y-%m-%d')
            end_date = self.end_date.get_date().strftime('%Y-%m-%d')
            exercise_type = None if self.exercise_filter.get() == 'All' else self.exercise_filter.get()
            activities = self.db.get_filtered_activities(start_date, end_date, exercise_type)

        metric = self.chart_metric.get().split(' ')[0].lower()
        self.charts.plot_activity_summary(activities, metric)


def main():
    root = tk.Tk()
    app = SportsJournal(root)
    root.mainloop()


if __name__ == "__main__":
    main()
