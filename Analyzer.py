import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import RectangleSelector
from scipy.interpolate import interp1d
from matplotlib.patches import Rectangle
import tkinter as tk
from tkinter import filedialog
from tkinter import ttk


class PressureFoilAnalyzer:

    def __init__(self, image_path, foil_type, min_pressure=None, max_pressure=None):

        #Initialize Foil Type
        self.foil_type = foil_type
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

        self.foil_type_list = list(self.foil_ranges.keys())

        #Pressure-density calibration, according to PDF functions, Define calibration data for "A" humidity zone
        self.pressure_density_calibrator = {
            self.foil_type_list[2]: {
                "density": [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0,
                            1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4],
                "pressure": [28, 32, 37, 41, 43, 47, 50, 54, 57, 62, 65, 68, 71, 75, 78, 81, 85, 88, 92, 96, 100, 104,
                             108, 112, 115],
            },
            self.foil_type_list[3]: {
                "density": [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0,
                            1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4],
                "pressure": [71, 85, 99, 113, 142, 156, 170, 184, 213, 227, 241, 255, 284, 298, 312, 326, 356, 370, 384,
                             398, 427, 441, 455, 469, 498],
            },
            self.foil_type_list[4]: {
                "density": [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0,
                            1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4],
                "pressure": [284, 355, 426, 497, 569, 640, 711, 782, 853, 925, 996, 1067, 1138, 1210, 1281, 1352, 1422,
                             1493, 1564, 1635, 1707, 1778, 1849, 1920, 1992],
            },
            self.foil_type_list[5]: {
                "density": [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0,
                            1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4],
                "pressure": [1422, 1707, 1992, 2277, 2844, 3129, 3414, 3699, 4266, 4551, 4836, 5121, 5688, 5973, 6258,
                             6543, 7110, 7395, 7680, 7965, 8532, 8817, 9102, 9387, 9954],
            },
            self.foil_type_list[7]: {
                "density": [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0,
                            1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4],
                "pressure": [7110, 8529, 9948, 11367, 12798, 14217, 15636, 17055, 18486, 19905, 21324, 22743, 24174,
                             25593, 27012, 28431, 29862, 31281, 32700, 34119, 35550, 36969, 38388, 39807, 41238],
            },
            self.foil_type_list[8]: {
                "density": [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0,
                            1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4],
                "pressure": [18750, 21600, 24450, 27300, 30150, 33000, 35850, 38700, 41550, 44400, 47250, 50100, 52950,
                             55800, 58650, 61500, 64350, 67200, 70050, 72900, 75750, 78600, 81450, 84300, 87150],
            },
        }


        # Load Image and convert it into a RED RGB scale, Initialize
        self.image = cv2.imread(image_path)
        self.image = cv2.cvtColor(self.image, cv2.COLOR_BGR2RGB)
        self.red_channel = self.image[:, :, 0]

        # Load Image and convert it into GREYSCALE
        self.image_grey = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

        self.fig, self.ax = plt.subplots()
        self.ax.imshow(self.image)
        self.rect_selector = RectangleSelector(self.ax, self.on_select,
                                               button=[1], minspanx=5, minspany=5, spancoords='pixels', interactive=True)
        #Set Min and Max Pressures
        self.min_pressure = min_pressure
        self.max_pressure = max_pressure

        #Initialize Pressure scales, scaling, and calibration
        self.calibration_folder = "calibration"
        self.density_scale = self.create_density_mapping(self.calibration_folder)
        #self.pressure_scale = self.create_pressure_scale()

        # Remove grid
        self.ax.grid(False)

        # Connect mouse motion
        self.cid = self.fig.canvas.mpl_connect('motion_notify_event', self.show_pressure)
        self.highlighted = None

        if self.min_pressure is not None and self.max_pressure is not None:
            self.apply_filter()

    def create_density_mapping(self, calibration_folder):
        """
        Create a density scale and intensity-to-density mapping based on calibration images.

        Parameters:
            calibration_folder (str): Path to the folder containing calibration images named as "calibration_[density].png".

        Returns:
            function: A function that maps intensity to density and can handle arrays.
        """
        intensity_values = []
        density_values = []

        # Iterate through calibration images in the folder
        for file in os.listdir(calibration_folder):
            if file.startswith("calibration_") and file.endswith(".png"):
                # Extract density value from the file name
                density = float(file.split("_")[1].replace(".png", ""))

                # Load the image
                image_path = os.path.join(calibration_folder, file)
                image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)  # Load as grayscale

                # Compute the average intensity
                avg_intensity = np.mean(image)

                # Append to the lists
                intensity_values.append(avg_intensity)
                density_values.append(density)

        # Ensure proper sorting by intensity
        sorted_indices = np.argsort(intensity_values)
        intensity_values = np.array(intensity_values)[sorted_indices]
        density_values = np.array(density_values)[sorted_indices]

        # Add custom handling for intensity = 255 -> density = 0
        if 255 not in intensity_values:
            intensity_values = np.append(intensity_values, 255)
            density_values = np.append(density_values, 0)

        # Create an interpolator
        intensity_to_density = interp1d(intensity_values, density_values, kind="linear", fill_value="extrapolate")

        # Return a function that maps intensity to density and supports arrays
        def map_intensity_to_density(intensity):
            if isinstance(intensity, np.ndarray):
                return intensity_to_density(intensity)
            else:
                return float(intensity_to_density(intensity))

        return map_intensity_to_density

    '''
    def create_pressure_scale(self):
        min_pressure, max_pressure = self.foil_ranges[self.foil_type]
        max_intensity = np.max(self.red_channel)

        # Example intensity-to-density mapping (replace with real calibration data)
        intensity_values = [50, 100, 150, 200, 255]  # Your red_channel intensity values
        density_values = [0.2, 0.4, 0.6, 0.8, 1.0]  # Corresponding density values
        intensity_to_density = interp1d(intensity_values, density_values, kind="linear", fill_value="extrapolate")

        # Pressure scale function
        return lambda intensity: (
                (float(intensity_to_density(intensity)) / 1.4)  # Normalize density (1.4 max density in chart)
                * (max_pressure - min_pressure) + min_pressure
        )
    '''

    def get_pressure(self, film_type, color_density):
        """
        Calculate the pressure based on film type and color density.

        Parameters:
            film_type (str): Type of the pressure film (e.g., 'Ultra Low', 'Super Low', etc.)
            color_density (float): Color density value from the exposed film

        Returns:
            float: Interpolated pressure value in PSI
            float: Interpolated pressure value in MPa
        """

        # Validate inputs
        if film_type not in self.pressure_density_calibrator:
            print(f"Invalid film type. Available types: {list(self.pressure_density_calibrator.keys())}")
            #pressure_psi = self.pressure_scale(color_density)
            #pressure_MPa = pressure_psi * 0.00689476
            #return pressure_psi, pressure_MPa
            return 0, 0
            # Validate inputs

        # White Pixel = 0 density = 0 pressure
        if color_density == 0:
            #print(f"Identified White Pixel, 0 pressure!")
            return 0, 0

        # Interpolate pressure
        film_data = self.pressure_density_calibrator[film_type]
        interpolator = interp1d(film_data["density"], film_data["pressure"], kind="linear",
                                fill_value="extrapolate")
        pressure_psi = float(interpolator(color_density))
        pressure_mpa = pressure_psi * 0.00689476
        return pressure_psi, pressure_mpa

    def get_density(self, film_type, pressure):
        """
        Calculate the density based on film type and pressure.

        Parameters:
            film_type (str): Type of the pressure film (e.g., 'Ultra Low', 'Super Low', etc.)
            pressure (float): Pressure value in PSI

        Returns:
            float: Interpolated density value
        """
        # Validate inputs
        if film_type not in self.pressure_density_calibrator:
            print(f"Invalid film type. Available types: {list(self.pressure_density_calibrator.keys())}")
            return 0

        # Interpolate density
        film_data = self.pressure_density_calibrator[film_type]
        interpolator = interp1d(film_data["pressure"], film_data["density"], kind="linear",
                                fill_value="extrapolate")
        density = float(interpolator(pressure))
        return density

    def show_pressure(self, event):
        if event.xdata and event.ydata:
            x, y = int(event.xdata), int(event.ydata)
            intensity_color = self.red_channel[y, x]
            intensity_grey =  self.image_grey[y, x]
            intensity = intensity_grey
            print(f"Intensity at ({x}, {y}): {intensity}")
            try:
                density = self.density_scale(intensity)
                print(f"This means density is {density}")
                pressure_psi, pressure_mpa = self.get_pressure(self.foil_type, density)
                self.ax.set_title(f"Pressure: {pressure_mpa:.3f} MPa / {pressure_psi:.3f} PSI")

            except Exception as e:
                print(f"Error calculating pressure: {e}")
            self.fig.canvas.draw_idle()

    def apply_filter(self):
        """
        Filter the image to only show pixels within the defined pressure range.
        Other pixels are drawn white.
        """
        if self.min_pressure is None or self.max_pressure is None:
            print("Min and max pressure values must be defined.")
            return

        # Map intensities to densities
        density_image = self.density_scale(self.image_grey)
        print(density_image)
        print(f"Density image shape: {density_image.shape}")
        print(f"Sample densities: {density_image[:10, :10]}")  # Print a sample of the densities

        # Identify pixels within the pressure range
        valid_pixels = np.zeros_like(self.image_grey, dtype=bool)
        for y in range(self.image_grey.shape[0]):
            for x in range(self.image_grey.shape[1]):
                density = density_image[y, x]
                _ , pressure_mpa = self.get_pressure(self.foil_type, density)
                if self.min_pressure <= pressure_mpa <= self.max_pressure:
                    valid_pixels[y, x] = True
                else:
                    print(f"Pixel ({x}, {y}) density: {density}, pressure: {pressure_mpa}")  # Debugging each pixel

        # Create a new image highlighting valid pixels
        filtered_image = np.ones_like(self.image) * 255  # White background
        filtered_image[valid_pixels] = self.image[valid_pixels]

        # Display the filtered image
        self.ax.imshow(filtered_image)
        self.fig.canvas.draw_idle()

    def on_select(self, eclick, erelease):
        # Get the coordinates of the selected region
        x1, y1 = int(eclick.xdata), int(eclick.ydata)
        x2, y2 = int(erelease.xdata), int(erelease.ydata)
        x1, x2 = sorted([x1, x2])
        y1, y2 = sorted([y1, y2])

        # Extract the selected region from the red OR grey channel
        selected_region_color = self.red_channel[y1:y2, x1:x2]
        selected_region_grey = self.image_grey[y1:y2, x1:x2]

        selected_region = selected_region_grey

        # Map intensities to densities
        density_region = np.array(self.density_scale(selected_region))

        # Calculate the average density
        average_density = np.mean(density_region)

        # Get the average pressure
        average_pressure_psi, average_pressure_mpa = self.get_pressure(self.foil_type, float(average_density))

        # Update the plot title with the average pressure
        self.ax.set_title(
            f"Average Pressure in Selected Area: {average_pressure_mpa:.3f} MPa / {average_pressure_psi:.3f} PSI")
        self.fig.canvas.draw_idle()

    def run(self):
        plt.show()