import cv2
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import RectangleSelector
from matplotlib.patches import Rectangle
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from Analyzer import PressureFoilAnalyzer

class GUI:
    def __init__(self):
        # Initialize root window
        self.root = tk.Tk()
        self.root.title("Pressure Foil Analyzer")

        # Initialize variables
        self.image_path_var = tk.StringVar()
        self.foil_type_var = tk.StringVar()
        self.foil_properties_var = tk.StringVar()
        self.min_pressure_var = tk.StringVar()
        self.max_pressure_var = tk.StringVar()

        # Foil properties dictionary
        self.foil_ranges = {
            "Ultra Extreme Low Pressure (5LV)": (0.006, 0.05),
            "Extreme Low Pressure (4LW)": (0.05, 0.2),
            "Ultra Super Low Pressure (LLLW)": (0.2, 0.6),
            "Super Low Pressure (LLW)": (0.5, 2.5),
            "Low Pressure (LW)": (2.5, 10),
            "Medium Pressure (MW)": (10, 50),
            "Medium Pressure (MS)": (10, 50),
            "High Pressure (HS)": (50, 130),
            "Super High Pressure (HHS)": (130, 300)
        }

        # Create UI elements
        self.frame = tk.Frame(self.root, padx=10, pady=10)
        self.frame.pack()

        tk.Label(self.frame, text="Select Image:").grid(row=0, column=0, sticky="w")
        self.image_entry = tk.Entry(self.frame, textvariable=self.image_path_var, width=40)
        self.image_entry.grid(row=0, column=1, padx=5)
        self.browse_button = tk.Button(self.frame, text="Browse", command=self.browse_image)
        self.browse_button.grid(row=0, column=2, padx=5)

        tk.Label(self.frame, text="Select Foil Type:").grid(row=1, column=0, sticky="w")
        self.foil_types = list(self.foil_ranges.keys())
        self.foil_dropdown = ttk.Combobox(self.frame, textvariable=self.foil_type_var, values=self.foil_types, width=30, state="readonly")
        self.foil_dropdown.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        self.foil_dropdown.bind("<<ComboboxSelected>>", self.update_foil_properties)

        self.foil_properties_label = tk.Label(self.frame, textvariable=self.foil_properties_var, width=30, anchor="w")
        self.foil_properties_label.grid(row=1, column=2, padx=5, sticky="w")

        tk.Label(self.frame, text="Filter Min Pressure (MPa):").grid(row=2, column=0, sticky="w")
        self.min_pressure_entry = tk.Entry(self.frame, textvariable=self.min_pressure_var, width=6)
        self.min_pressure_entry.grid(row=2, column=1, sticky="w", padx=5)

        tk.Label(self.frame, text="Filter Max Pressure (MPa):").grid(row=3, column=0, sticky="w")
        self.max_pressure_entry = tk.Entry(self.frame, textvariable=self.max_pressure_var, width=6)
        self.max_pressure_entry.grid(row=3, column=1, sticky="w", padx=5)

        self.ok_button = tk.Button(self.frame, text="OK", command=self.open_analyzer)
        self.ok_button.grid(row=4, column=0, columnspan=3, pady=10)

        # Start the main loop
        self.root.mainloop()

    def browse_image(self):
        path = filedialog.askopenfilename(title="Select the Pressure Foil Image",
                                          filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp")])
        self.image_path_var.set(path)

    def update_foil_properties(self, *args):
        foil_type = self.foil_type_var.get()
        if foil_type in self.foil_ranges:
            min_pressure, max_pressure = self.foil_ranges[foil_type]
            self.foil_properties_var.set(f"{min_pressure:.3f} - {max_pressure:.3f} MPa")
        else:
            self.foil_properties_var.set("")

    def open_analyzer(self):
        image_path = self.image_path_var.get()
        foil_type = self.foil_type_var.get()

        if not image_path:
            messagebox.showerror("Error", "Please select an image file.")
            return

        if not foil_type:
            messagebox.showerror("Error", "Please select a foil type.")
            return

        try:
            min_pressure = float(self.min_pressure_var.get()) if self.min_pressure_var.get() else None
            max_pressure = float(self.max_pressure_var.get()) if self.max_pressure_var.get() else None
        except ValueError:
            messagebox.showerror("Error", "Invalid pressure range values.")
            return

        if min_pressure is None or max_pressure is None:
            analyzer = PressureFoilAnalyzer(image_path, foil_type)
        else:
            min_foil_pressure, max_foil_pressure = self.foil_ranges[foil_type]
            if min_pressure < min_foil_pressure or max_pressure > max_foil_pressure:
                messagebox.showerror("Error", "Pressure values are out of the foil's range.")
                return
            analyzer = PressureFoilAnalyzer(image_path, foil_type, min_pressure, max_pressure)

        analyzer.run()

        # Reopen the dialog window when the matplotlib window closes
        self.root.deiconify()
