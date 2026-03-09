import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from datetime import datetime, timedelta

class Charts:
    def __init__(self, master, colors):
        self.master = master
        self.colors = colors

        # Create figure with improved styling
        self.figure = Figure(figsize=(6, 4), dpi=100, facecolor=self.colors['light'])
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.master)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Set style to a built-in modern style
        plt.style.use('ggplot')

    def plot_activity_summary(self, activities, metric='duration'):
        self.figure.clear()

        # Create subplot with grid
        ax = self.figure.add_subplot(111)
        ax.grid(True, linestyle='--', alpha=0.3, color=self.colors['text_light'])

        if not activities:
            ax.text(0.5, 0.5, 'No data available',
                   horizontalalignment='center',
                   verticalalignment='center',
                   fontsize=12,
                   color=self.colors['text_light'])
            self.canvas.draw()
            return

        # Group data by date
        data = {}
        for activity in activities:
            date = datetime.strptime(activity[1], '%Y-%m-%d').date()
            if metric == 'duration':
                value = activity[3]  # duration
            elif metric == 'distance':
                value = activity[4] or 0  # distance
            elif metric == 'calories':
                value = activity[5] or 0  # calories

            if date in data:
                data[date] += value
            else:
                data[date] = value

        dates = sorted(data.keys())
        values = [data[date] for date in dates]

        # Plot with improved styling
        line = ax.plot(dates, values, marker='o', linestyle='-', linewidth=2.5, 
                      markersize=8, color=self.colors['primary'])[0]

        # Add gradient fill under the line
        ax.fill_between(dates, values, alpha=0.2, color=self.colors['primary'])

        # Customize the plot
        ax.set_xlabel('Date', fontsize=10, color=self.colors['text'])
        ylabel = {
            'duration': 'Duration (minutes)',
            'distance': 'Distance (km)',
            'calories': 'Calories'
        }
        ax.set_ylabel(ylabel[metric], fontsize=10, color=self.colors['text'])
        ax.set_title(f'{metric.capitalize()} Over Time',
                    fontsize=12,
                    color=self.colors['dark'],
                    pad=20)

        # Style the axes
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color(self.colors['text_light'])
        ax.spines['bottom'].set_color(self.colors['text_light'])

        # Format dates and style x-axis labels
        date_formatter = plt.matplotlib.dates.DateFormatter('%d %b %Y')
        ax.xaxis.set_major_formatter(date_formatter)
        ax.xaxis.set_major_locator(plt.matplotlib.dates.AutoDateLocator())
        
        plt.setp(ax.get_xticklabels(), 
                rotation=45, 
                ha='right',
                color=self.colors['text'],
                fontsize=9)
        plt.setp(ax.get_yticklabels(), 
                color=self.colors['text'])
        
        # Adjust figure size to prevent label cutoff
        self.figure.subplots_adjust(bottom=0.2)

        # Add value labels on points
        for x, y in zip(dates, values):
            ax.annotate(f'{y:.0f}',
                       (x, y),
                       textcoords="offset points",
                       xytext=(0, 10),
                       ha='center',
                       fontsize=9,
                       color=self.colors['text'],
                       bbox=dict(boxstyle='round,pad=0.5', 
                               fc=self.colors['white'], 
                               ec=self.colors['text_light'],
                               alpha=0.8))

        # Set background color
        ax.set_facecolor(self.colors['white'])

        # Add subtle grid
        ax.grid(True, linestyle='--', alpha=0.2, color=self.colors['text_light'])

        # Adjust layout to prevent label cutoff
        self.figure.tight_layout()

        self.canvas.draw()

    def clear(self):
        self.figure.clear()
        self.canvas.draw()