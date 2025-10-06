"""
weather_app.py
Simple desktop weather app using Tkinter and OpenWeatherMap API.

Usage:
1. Put your API key in the API_KEY variable below.
2. Run: python weather_app.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import requests
from io import BytesIO

# Optional: image handling with Pillow
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False

# --------- CONFIG ----------
API_KEY = "ae10f66979bb88d29932c50e3e9e1967"  # <-- replace with your key
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
UNITS = "metric"  # use "imperial" for Fahrenheit
# ---------------------------

class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Weather App")
        self.resizable(False, False)
        self._build_ui()
        self.icon_image = None  # keep reference to PhotoImage if used

    def _build_ui(self):
        pad = 10
        container = ttk.Frame(self, padding=pad)
        container.grid(row=0, column=0)

        # Title
        ttk.Label(container, text="Weather App", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, columnspan=3, pady=(0,8))

        # City entry
        self.city_var = tk.StringVar()
        entry = ttk.Entry(container, textvariable=self.city_var, width=30, font=("Segoe UI", 12))
        entry.grid(row=1, column=0, columnspan=2, padx=(0,8))
        entry.bind("<Return>", lambda e: self.get_weather())

        search_btn = ttk.Button(container, text="Search", command=self.get_weather)
        search_btn.grid(row=1, column=2)

        # Separator
        ttk.Separator(container, orient="horizontal").grid(row=2, column=0, columnspan=3, sticky="ew", pady=(8,8))

        # Result area
        self.result_frame = ttk.Frame(container)
        self.result_frame.grid(row=3, column=0, columnspan=3)

        self.city_label = ttk.Label(self.result_frame, text="", font=("Segoe UI", 14, "bold"))
        self.city_label.grid(row=0, column=0, sticky="w")

        # Icon (optional)
        self.icon_label = ttk.Label(self.result_frame)
        self.icon_label.grid(row=0, column=1, rowspan=3, padx=(10,0))

        self.temp_label = ttk.Label(self.result_frame, text="", font=("Segoe UI", 12))
        self.temp_label.grid(row=1, column=0, sticky="w", pady=(6,0))

        self.desc_label = ttk.Label(self.result_frame, text="", font=("Segoe UI", 11))
        self.desc_label.grid(row=2, column=0, sticky="w")

        self.extra_label = ttk.Label(self.result_frame, text="", font=("Segoe UI", 10))
        self.extra_label.grid(row=3, column=0, columnspan=2, sticky="w", pady=(6,0))

        # Padding on all children
        for child in container.winfo_children():
            child.grid_configure(padx=4, pady=4)

    def get_weather(self):
        city = self.city_var.get().strip()
        if not city:
            messagebox.showinfo("Info", "Please enter a city name.")
            return
        if API_KEY == "YOUR_OPENWEATHERMAP_API_KEY" or not API_KEY:
            messagebox.showerror("API Key Missing", "Put your OpenWeatherMap API key in the API_KEY variable in the script.")
            return

        params = {"q": city, "appid": API_KEY, "units": UNITS}
        try:
            resp = requests.get(BASE_URL, params=params, timeout=8)
            resp.raise_for_status()
            data = resp.json()
            self._update_ui(data)
        except requests.exceptions.HTTPError as he:
            if resp.status_code == 404:
                messagebox.showerror("Not found", f"City '{city}' not found.")
            else:
                messagebox.showerror("HTTP Error", f"Error: {he}")
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Network Error", f"Could not fetch data:\n{e}")
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error:\n{e}")

    def _update_ui(self, data):
        # Extract useful fields
        name = data.get("name", "Unknown location")
        sys = data.get("sys", {})
        country = sys.get("country", "")
        main = data.get("main", {})
        weather_list = data.get("weather", [])
        wind = data.get("wind", {})

        temp = main.get("temp")
        feels = main.get("feels_like")
        humidity = main.get("humidity")
        desc = weather_list[0].get("description", "").title() if weather_list else ""
        icon_code = weather_list[0].get("icon") if weather_list else None
        wind_speed = wind.get("speed")

        # Update labels
        loc_text = f"{name}, {country}" if country else name
        self.city_label.config(text=loc_text)
        self.temp_label.config(text=f"Temperature: {temp} °{ 'C' if UNITS=='metric' else 'F' } (Feels like {feels})")
        self.desc_label.config(text=f"Condition: {desc}")
        extras = f"Humidity: {humidity}%"
        if wind_speed is not None:
            extras += f"    Wind: {wind_speed} m/s"
        self.extra_label.config(text=extras)

        # Load icon if possible
        if icon_code and PIL_AVAILABLE:
            try:
                icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
                r = requests.get(icon_url, timeout=6)
                r.raise_for_status()
                im = Image.open(BytesIO(r.content)).resize((64,64))
                self.icon_image = ImageTk.PhotoImage(im)
                self.icon_label.config(image=self.icon_image)
            except Exception:
                self.icon_label.config(image="", text="")
        else:
            self.icon_label.config(image="", text="")

if __name__ == "__main__":
    app = WeatherApp()
    app.mainloop()
