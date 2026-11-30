import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageOps

BG = "#ECE9D8"
BLUE = "#316AC5"
WHITE = "#FFFFFF"
BLACK = "#000000"
GRAY = "#808080"
FONT = ("Tahoma", 9)

CHARSETS = {
    "Standard ASCII": "@%#*+=-:. ",
    "Blocks": "█▓▒░ ",
    "Numbers": "9876543210 ",
    "Letters": "WMB8&%$#*+=-:. ",
    "Simple": "#@+-. "
}

SIZE_PRESETS = {
    "Tiny": 30,
    "Small": 50,
    "Medium": 80,
    "Large": 120,
    "Custom": 100
}


class XPAsciiConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("Image to Text Art Converter")
        self.root.geometry("1050x740")
        self.root.minsize(850, 600)
        self.root.configure(bg=BG)

        self.image = None
        self.preview_photo = None
        self.width_value = tk.IntVar(value=80)
        self.charset_value = tk.StringVar(value="Standard ASCII")
        self.invert_value = tk.BooleanVar(value=False)
        self.size_value = tk.StringVar(value="Medium")

        self.build_interface()

    def build_interface(self):
        header = tk.Frame(
            self.root,
            bg=BLUE,
            height=42,
            relief="raised",
            bd=2
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="  Image to Text Art Converter",
            bg=BLUE,
            fg=WHITE,
            font=("Tahoma", 12, "bold"),
            anchor="w"
        ).pack(side="left", fill="y")

        toolbar = tk.Frame(
            self.root,
            bg=BG,
            relief="raised",
            bd=2,
            padx=6,
            pady=5
        )
        toolbar.pack(fill="x")

        self.xp_button(toolbar, "Open Image", self.open_image).pack(side="left", padx=3)
        self.xp_button(toolbar, "Convert", self.convert_image).pack(side="left", padx=3)
        self.xp_button(toolbar, "Copy Text", self.copy_text).pack(side="left", padx=3)
        self.xp_button(toolbar, "Save TXT", self.save_text).pack(side="left", padx=3)

        content = tk.Frame(self.root, bg=BG, padx=8, pady=8)
        content.pack(fill="both", expand=True)

        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        preview_panel = self.xp_panel(content, "Image Preview")
        preview_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        self.preview_label = tk.Label(
            preview_panel,
            text="No image loaded\n\nClick Open Image to begin",
            bg=WHITE,
            fg=GRAY,
            font=("Tahoma", 10),
            relief="sunken",
            bd=2
        )
        self.preview_label.pack(fill="both", expand=True, padx=8, pady=8)

        output_panel = self.xp_panel(content, "Text Art Output")
        output_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        output_inner = tk.Frame(output_panel, bg=BG)
        output_inner.pack(fill="both", expand=True, padx=8, pady=8)

        self.output = tk.Text(
            output_inner,
            bg=WHITE,
            fg=BLACK,
            font=("Consolas", 6),
            wrap="none",
            relief="sunken",
            bd=2,
            padx=5,
            pady=5,
            undo=True
        )

        output_scroll_y = tk.Scrollbar(
            output_inner,
            orient="vertical",
            command=self.output.yview
        )

        output_scroll_x = tk.Scrollbar(
            output_inner,
            orient="horizontal",
            command=self.output.xview
        )

        self.output.configure(
            yscrollcommand=output_scroll_y.set,
            xscrollcommand=output_scroll_x.set
        )

        self.output.grid(row=0, column=0, sticky="nsew")
        output_scroll_y.grid(row=0, column=1, sticky="ns")
        output_scroll_x.grid(row=1, column=0, sticky="ew")

        output_inner.grid_rowconfigure(0, weight=1)
        output_inner.grid_columnconfigure(0, weight=1)

        settings = self.xp_panel(self.root, "Conversion Settings")
        settings.pack(fill="x", padx=8, pady=(0, 8))

        settings_inner = tk.Frame(settings, bg=BG, padx=10, pady=8)
        settings_inner.pack(fill="x")

        tk.Label(
            settings_inner,
            text="Output Size:",
            bg=BG,
            font=FONT
        ).grid(row=0, column=0, sticky="w")

        size_menu = tk.OptionMenu(
            settings_inner,
            self.size_value,
            *SIZE_PRESETS.keys(),
            command=self.change_size
        )
        size_menu.config(
            bg=BG,
            font=FONT,
            relief="raised",
            bd=2,
            width=10
        )
        size_menu.grid(row=0, column=1, padx=5)

        tk.Label(
            settings_inner,
            text="Output Width:",
            bg=BG,
            font=FONT
        ).grid(row=0, column=2, padx=(12, 0))

        self.width_label = tk.Label(
            settings_inner,
            text="80 characters",
            bg=BG,
            font=FONT,
            width=13
        )
        self.width_label.grid(row=0, column=4, padx=5)

        self.width_slider = tk.Scale(
            settings_inner,
            from_=20,
            to=180,
            orient="horizontal",
            variable=self.width_value,
            command=self.update_width,
            bg=BG,
            highlightthickness=0,
            length=190
        )
        self.width_slider.grid(row=0, column=3, padx=5)

        tk.Label(
            settings_inner,
            text="Character Set:",
            bg=BG,
            font=FONT
        ).grid(row=1, column=0, pady=(8, 0), sticky="w")

        charset_menu = tk.OptionMenu(
            settings_inner,
            self.charset_value,
            *CHARSETS.keys(),
            command=self.convert_image
        )
        charset_menu.config(
            bg=BG,
            font=FONT,
            relief="raised",
            bd=2,
            width=14
        )
        charset_menu.grid(row=1, column=1, pady=(8, 0), sticky="w")

        invert_check = tk.Checkbutton(
            settings_inner,
            text="Invert Colors",
            variable=self.invert_value,
            command=self.convert_image,
            bg=BG,
            activebackground=BG,
            font=FONT
        )
        invert_check.grid(
            row=1,
            column=2,
            columnspan=2,
            pady=(8, 0),
            sticky="w"
        )

        self.status = tk.Label(
            self.root,
            text="Ready",
            bg=BG,
            fg=BLACK,
            font=("Tahoma", 8),
            relief="sunken",
            bd=1,
            anchor="w",
            padx=6
        )
        self.status.pack(fill="x", side="bottom")

    def xp_button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=FONT,
            bg=BG,
            fg=BLACK,
            activebackground="#D6D2C2",
            relief="raised",
            bd=2,
            padx=12,
            pady=3,
            cursor="hand2"
        )

    def xp_panel(self, parent, title):
        outer = tk.Frame(
            parent,
            bg=BG,
            relief="groove",
            bd=2
        )

        title_bar = tk.Frame(outer, bg=BLUE, height=25)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)

        tk.Label(
            title_bar,
            text=f"  {title}",
            bg=BLUE,
            fg=WHITE,
            font=("Tahoma", 9, "bold"),
            anchor="w"
        ).pack(fill="both", expand=True)

        return outer

    def open_image(self):
        path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
                ("All Files", "*.*")
            ]
        )

        if not path:
            return

        try:
            self.image = Image.open(path).convert("RGB")
            self.show_preview()
            self.status.config(text=f"Loaded: {path}")
            self.convert_image()

        except Exception as error:
            messagebox.showerror(
                "Image Error",
                f"Could not open image:\n{error}"
            )

    def show_preview(self):
        if self.image is None:
            return

        preview = self.image.copy()
        preview.thumbnail((450, 450))

        self.preview_photo = ImageTk.PhotoImage(preview)
        self.preview_label.config(image=self.preview_photo, text="")

    def change_size(self, value):
        width = SIZE_PRESETS.get(value, 80)
        self.width_value.set(width)
        self.width_label.config(text=f"{width} characters")
        self.width_slider.set(width)
        self.convert_image()

    def update_width(self, value):
        width = int(float(value))
        self.width_label.config(text=f"{width} characters")

        if self.size_value.get() != "Custom":
            self.size_value.set("Custom")

        if self.image is not None:
            self.convert_image()

    def convert_image(self, value=None):
        if self.image is None:
            return

        try:
            width = self.width_value.get()
            chars = CHARSETS[self.charset_value.get()]

            height = max(
                1,
                int(self.image.height / self.image.width * width * 0.48)
            )

            resized = self.image.resize(
                (width, height),
                Image.Resampling.LANCZOS
            )

            grayscale = ImageOps.grayscale(resized)

            if self.invert_value.get():
                grayscale = ImageOps.invert(grayscale)

            pixels = list(grayscale.getdata())
            result = []

            for y in range(height):
                line = []

                for x in range(width):
                    brightness = pixels[y * width + x]
                    index = int(brightness / 255 * (len(chars) - 1))
                    index = len(chars) - 1 - index
                    line.append(chars[index])

                result.append("".join(line).rstrip())

            art = "\n".join(result)

            self.output.delete("1.0", "end")
            self.output.insert("1.0", art)

            self.status.config(
                text=f"Conversion complete - {width} x {height} characters"
            )

        except Exception as error:
            messagebox.showerror("Conversion Error", str(error))

    def copy_text(self):
        text = self.output.get("1.0", "end-1c")

        if not text.strip():
            messagebox.showinfo("Nothing to Copy", "Convert an image first.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.status.config(text="Text art copied to clipboard.")

    def save_text(self):
        text = self.output.get("1.0", "end-1c")

        if not text.strip():
            messagebox.showinfo("Nothing to Save", "Convert an image first.")
            return

        path = filedialog.asksaveasfilename(
            title="Save Text Art",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")]
        )

        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(text)

            self.status.config(text=f"Saved: {path}")

        except Exception as error:
            messagebox.showerror("Save Error", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    app = XPAsciiConverter(root)
    root.mainloop()
