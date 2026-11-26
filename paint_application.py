import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk


PEACH_BG = "#FFE8D6"
PEACH_PANEL = "#FFD7BA"
PEACH_BUTTON = "#FFBE98"
PEACH_HOVER = "#FFA877"
TEXT_COLOR = "#5C3D2E"
FONT_MAIN = ("Arial", 9, "bold")

CANVAS_WIDTH = 700
CANVAS_HEIGHT = 400
HISTORY_LIMIT = 30


root = tk.Tk()
root.title("My Paint Application")
root.geometry("1040x760")
root.configure(bg=PEACH_BG)
root.resizable(False, False)

title_label = tk.Label(
    root, text="MY PAINT APPLICATION",
    bg=PEACH_BG, fg=TEXT_COLOR, font=("Arial", 17, "bold")
)
title_label.pack(pady=(10, 3))


canvas_frame = tk.Frame(root, bg=PEACH_BUTTON, padx=4, pady=4)
canvas_frame.pack(padx=15, pady=8)

canvas = tk.Canvas(
    canvas_frame, width=CANVAS_WIDTH, height=CANVAS_HEIGHT,
    bg="white", cursor="cross", highlightthickness=0
)
canvas.pack()


image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
draw = ImageDraw.Draw(image)
canvas_image = None


current_color = "black"
brush_size = 5
tool = "brush"
fill_shapes = False

start_x = start_y = None
last_x = last_y = None
preview_shape = None
history = []
action_started = False

def save_undo_state():
    """Save a copy of the image before a new drawing action."""
    history.append(image.copy())
    if len(history) > HISTORY_LIMIT:
        history.pop(0)
    undo_button.config(state="normal")

def undo():
    """Restore the image from before the most recent drawing action."""
    global image, draw, preview_shape, action_started
    if not history:
        return
    image = history.pop()
    draw = ImageDraw.Draw(image)
    preview_shape = None
    action_started = False
    refresh_canvas()
    if not history:
        undo_button.config(state="disabled")


def refresh_canvas():
    """Display the Pillow image on the Tkinter canvas."""
    global canvas_image
    canvas.delete("all")
    canvas_image = ImageTk.PhotoImage(image)
    canvas.create_image(0, 0, anchor="nw", image=canvas_image)

def set_tool(selected_tool):
    """Select the brush, eraser, or a shape tool."""
    global tool
    tool = selected_tool
    tool_status.config(text=f"Active tool: {tool.title()}")

def change_brush_size(value):
    """Update brush thickness from the 1-to-100 slider."""
    global brush_size
    brush_size = int(float(value))
    size_status.config(text=str(brush_size))

def choose_color():
    """Open the color chooser and use the selected color."""
    global current_color
    selected = colorchooser.askcolor(
        color=current_color, title="Choose a drawing color"
    )
    if selected[1]:
        set_color(selected[1])

def set_color(new_color):
    """Change the active drawing color and update the color indicator."""
    global current_color
    current_color = new_color
    color_indicator.config(bg=current_color)
    color_status.config(text=current_color.upper())
   
    set_tool("brush")

def toggle_fill():
    """Turn filled rectangle and oval drawing on or off."""
    global fill_shapes
    fill_shapes = not fill_shapes
    fill_button.config(text=f"Fill: {'ON' if fill_shapes else 'OFF'}")


def start_drawing(event):
    """Remember the starting mouse position and prepare one undo action."""
    global last_x, last_y, start_x, start_y, action_started
    last_x, last_y = event.x, event.y
    start_x, start_y = event.x, event.y
    action_started = False

def draw_motion(event):
    """Draw a freehand stroke or show a temporary shape preview."""
    global last_x, last_y, action_started

    if tool in ("brush", "eraser"):
        if not action_started:
            save_undo_state()
            action_started = True

        color = "white" if tool == "eraser" else current_color

       
        draw.line(
            (last_x, last_y, event.x, event.y),
            fill=color, width=brush_size
        )
        radius = max(1, brush_size // 2)
        draw.ellipse(
            (last_x-radius, last_y-radius, last_x+radius, last_y+radius),
            fill=color
        )
        draw.ellipse(
            (event.x-radius, event.y-radius,
             event.x+radius, event.y+radius),
            fill=color
        )
        last_x, last_y = event.x, event.y
        refresh_canvas()
    else:
        preview_shape_drawing(event)


def shape_coordinates(event):
    """Return the bounding box coordinates for the current shape."""
    return (start_x, start_y, event.x, event.y)

def preview_shape_drawing(event):
    """Display a temporary shape while the mouse is being dragged."""
    global preview_shape
    if preview_shape is not None:
        canvas.delete(preview_shape)

    x1, y1, x2, y2 = shape_coordinates(event)
    if tool == "line":
        preview_shape = canvas.create_line(
            x1, y1, x2, y2, fill=current_color, width=brush_size
        )
    elif tool == "rectangle":
        preview_shape = canvas.create_rectangle(
            x1, y1, x2, y2, outline=current_color, width=brush_size,
            fill=current_color if fill_shapes else ""
        )
    elif tool == "oval":
        preview_shape = canvas.create_oval(
            x1, y1, x2, y2, outline=current_color, width=brush_size,
            fill=current_color if fill_shapes else ""
        )
    elif tool == "triangle":
        points = (x1, y2, (x1+x2)//2, y1, x2, y2)
        preview_shape = canvas.create_polygon(
            points, outline=current_color, width=brush_size,
            fill=current_color if fill_shapes else ""
        )

def finish_drawing(event):
    """Commit a completed shape to the Pillow image as one undo action."""
    global preview_shape, action_started
    if tool not in ("line", "rectangle", "oval", "triangle"):
        action_started = False
        return

    save_undo_state()
    x1, y1, x2, y2 = shape_coordinates(event)

    if tool == "line":
        draw.line((x1, y1, x2, y2), fill=current_color, width=brush_size)
    elif tool == "rectangle":
        draw.rectangle(
            (x1, y1, x2, y2),
            outline=current_color, width=brush_size,
            fill=current_color if fill_shapes else None
        )
    elif tool == "oval":
        draw.ellipse(
            (x1, y1, x2, y2),
            outline=current_color, width=brush_size,
            fill=current_color if fill_shapes else None
        )
    elif tool == "triangle":
        points = [(x1, y2), ((x1+x2)//2, y1), (x2, y2)]
        draw.polygon(
            points,
            outline=current_color,
            fill=current_color if fill_shapes else None
        )
      
        if not fill_shapes:
            draw.line(points + [points[0]], fill=current_color, width=brush_size)

    preview_shape = None
    action_started = False
    refresh_canvas()


def clear_canvas():
    """Ask for confirmation before replacing the drawing with a blank canvas."""
    global image, draw, preview_shape, history, action_started
    answer = messagebox.askyesno(
        "Clear Canvas",
        "Are you sure you want to clear the entire canvas?"
    )
    if answer:
        save_undo_state()
        image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
        draw = ImageDraw.Draw(image)
        preview_shape = None
        action_started = False
        refresh_canvas()

def open_image():
    """Open an image, resize it to the canvas, and make it undoable."""
    global image, draw, preview_shape, action_started
    file_path = filedialog.askopenfilename(
        title="Open an image",
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp"),
                   ("All files", ".")]
    )
    if not file_path:
        return
    try:
        opened_image = Image.open(file_path).convert("RGB")
        opened_image = opened_image.resize(
            (CANVAS_WIDTH, CANVAS_HEIGHT), Image.Resampling.LANCZOS
        )
        save_undo_state()
        image = opened_image
        draw = ImageDraw.Draw(image)
        preview_shape = None
        action_started = False
        refresh_canvas()
    except Exception as error:
        messagebox.showerror("Open Error", f"Could not open image:\n{error}")

def save_image():
    """Save the complete canvas image with the same dimensions and appearance."""
    file_path = filedialog.asksaveasfilename(
        title="Save your drawing",
        defaultextension=".png",
        filetypes=[("PNG Image", "*.png"),
                   ("JPEG Image", "*.jpg"),
                   ("Bitmap Image", "*.bmp")]
    )
    if not file_path:
        return
    try:
       
        image.convert("RGB").save(file_path)
        messagebox.showinfo(
            "Saved", f"Your drawing was saved successfully!\n{file_path}"
        )
    except Exception as error:
        messagebox.showerror("Save Error", f"Could not save image:\n{error}")


def make_button(parent, text, command, **kwargs):
    """Create a consistently styled button for the toolbar."""
    return tk.Button(
        parent, text=text, command=command,
        bg=PEACH_BUTTON, fg=TEXT_COLOR,
        activebackground=PEACH_HOVER, activeforeground=TEXT_COLOR,
        font=FONT_MAIN, relief="flat", padx=8, pady=5,
        cursor="hand2", **kwargs
    )


toolbar = tk.Frame(root, bg=PEACH_PANEL, padx=8, pady=7)
toolbar.pack(pady=(4, 3), fill="x", padx=18)

make_button(toolbar, "Brush", lambda: set_tool("brush")).pack(side="left", padx=3)
make_button(toolbar, "Eraser", lambda: set_tool("eraser")).pack(side="left", padx=3)
make_button(toolbar, "Line", lambda: set_tool("line")).pack(side="left", padx=3)
make_button(toolbar, "Rectangle", lambda: set_tool("rectangle")).pack(side="left", padx=3)
make_button(toolbar, "Oval", lambda: set_tool("oval")).pack(side="left", padx=3)
make_button(toolbar, "Triangle", lambda: set_tool("triangle")).pack(side="left", padx=3)

fill_button = make_button(toolbar, "Fill: OFF", toggle_fill)
fill_button.pack(side="left", padx=3)

tk.Label(
    toolbar, text="Brush size:", bg=PEACH_PANEL,
    fg=TEXT_COLOR, font=FONT_MAIN
).pack(side="left", padx=(8, 2))

size_slider = tk.Scale(
    toolbar, from_=1, to=100, orient="horizontal",
    command=change_brush_size, length=125,
    bg=PEACH_PANEL, fg=TEXT_COLOR,
    troughcolor=PEACH_BUTTON, highlightthickness=0
)
size_slider.set(5)
size_slider.pack(side="left", padx=2)

size_status = tk.Label(
    toolbar, text="5", bg=PEACH_PANEL, fg=TEXT_COLOR, font=FONT_MAIN, width=3
)
size_status.pack(side="left")

undo_button = make_button(toolbar, "Undo", undo, state="disabled")
undo_button.pack(side="left", padx=3)
make_button(toolbar, "Clear", clear_canvas).pack(side="left", padx=3)
make_button(toolbar, "Open", open_image).pack(side="left", padx=3)
make_button(toolbar, "Save", save_image).pack(side="left", padx=3)


color_toolbar = tk.Frame(root, bg=PEACH_PANEL, padx=8, pady=6)
color_toolbar.pack(pady=3)

tk.Label(
    color_toolbar, text="QUICK COLORS:", bg=PEACH_PANEL,
    fg=TEXT_COLOR, font=FONT_MAIN
).pack(side="left", padx=(2, 8))

quick_colors = [
    ("Black", "black"), ("Red", "red"), ("Blue", "blue"),
    ("Green", "green"), ("Yellow", "yellow"), ("Purple", "purple")
]
for label, color_value in quick_colors:
    color_button = tk.Button(
        color_toolbar, text=label, command=lambda c=color_value: set_color(c),
        bg=color_value, fg=("black" if color_value == "yellow" else "white"),
        activebackground=color_value, font=FONT_MAIN,
        relief="flat", padx=12, pady=5, cursor="hand2"
    )
    color_button.pack(side="left", padx=4)

color_indicator = tk.Label(
    color_toolbar, text="  ", bg=current_color,
    relief="sunken", width=3
)
color_indicator.pack(side="left", padx=(12, 4))

color_status = tk.Label(
    color_toolbar, text="BLACK", bg=PEACH_PANEL,
    fg=TEXT_COLOR, font=FONT_MAIN
)
color_status.pack(side="left", padx=2)

make_button(color_toolbar, "Choose Color", choose_color).pack(side="left", padx=8)

tool_status = tk.Label(
    root, text="Active tool: Brush", bg=PEACH_BG,
    fg=TEXT_COLOR, font=("Arial", 9, "italic")
)
tool_status.pack(pady=(2, 8))


canvas.bind("<Button-1>", start_drawing)
canvas.bind("<B1-Motion>", draw_motion)
canvas.bind("<ButtonRelease-1>", finish_drawing)

root.mainloop()