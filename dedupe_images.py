import os
import imagehash
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import messagebox, filedialog
from collections import defaultdict


def get_image_hash(filepath):
    """Generates a perceptual hash for an image."""
    try:
        with Image.open(filepath) as img:
            # phash (Perceptual Hash) is highly robust to resizing, compressions, and metadata changes
            return str(imagehash.phash(img))
    except Exception as e:
        # If the file is corrupted or not a valid image, skip it
        return None


def find_duplicates(folder_path):
    """Scans the directory recursively to find visually identical images."""
    hashes = defaultdict(list)
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'}

    print("Scanning files and generating visual hashes. Please wait...")

    # Walk through all directories and subdirectories
    for root, _, files in os.walk(folder_path):
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            if ext in valid_extensions:
                full_path = os.path.join(root, file)
                img_hash = get_image_hash(full_path)
                if img_hash:
                    hashes[img_hash].append(full_path)

    # Filter out unique images, keep only those with more than 1 file path
    duplicates = [paths for h, paths in hashes.items() if len(paths) > 1]

    # Sort files in each duplicate group by file size (Descending)
    # This ensures the highest quality/largest file is presented first!
    for group in duplicates:
        group.sort(key=lambda p: os.path.getsize(p), reverse=True)

    return duplicates


class DeduplicatorApp:
    def __init__(self, master, duplicates):
        self.master = master
        self.duplicates = duplicates
        self.current_index = 0

        self.master.title("Image Deduplicator")
        self.master.geometry("1000x750")

        # Main Layout Setup
        self.main_frame = tk.Frame(self.master)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Scrollable Canvas for images (in case a group has many duplicates)
        self.canvas = tk.Canvas(self.main_frame)
        self.scrollbar = tk.Scrollbar(self.main_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bottom Controls
        self.controls_frame = tk.Frame(self.master, bd=2, relief=tk.RAISED)
        self.controls_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_label = tk.Label(self.controls_frame, text="", font=("Arial", 12, "bold"))
        self.status_label.pack(side=tk.LEFT, padx=10, pady=10)

        # NEW: Auto-Delete ALL button
        self.btn_auto_delete = tk.Button(self.controls_frame, text="Auto-Delete ALL Remaining",
                                         command=self.auto_delete_all, bg="darkred", fg="white",
                                         font=("Arial", 10, "bold"))
        self.btn_auto_delete.pack(side=tk.LEFT, padx=10, pady=10)

        self.btn_skip = tk.Button(self.controls_frame, text="Keep All & Next Group", command=self.next_group,
                                  bg="lightgray")
        self.btn_skip.pack(side=tk.RIGHT, padx=10, pady=10)

        self.btn_delete = tk.Button(self.controls_frame, text="Delete Marked & Next", command=self.delete_and_next,
                                    bg="#ff6666", fg="white", font=("Arial", 10, "bold"))
        self.btn_delete.pack(side=tk.RIGHT, padx=10, pady=10)

        self.checkbox_vars = []
        self.photo_images = []  # Keep references to prevent garbage collection of images

        self.load_group()

    def load_group(self):
        """Loads the current group of duplicate images into the UI."""
        # Clear previous images
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.checkbox_vars.clear()
        self.photo_images.clear()

        # Check if we are done
        if self.current_index >= len(self.duplicates):
            messagebox.showinfo("Finished", "You have reviewed all duplicate groups!")
            self.master.quit()
            return

        group = self.duplicates[self.current_index]
        # Updated text to let user know about the zoom feature
        self.status_label.config(text=f"Group {self.current_index + 1} of {len(self.duplicates)} (Click Image to Zoom)")

        # Grid placement logic
        row, col = 0, 0
        max_cols = 3

        for i, path in enumerate(group):
            frame = tk.Frame(self.scrollable_frame, bd=3, relief=tk.RIDGE)
            frame.grid(row=row, column=col, padx=15, pady=15, sticky="n")

            try:
                # Load and resize image for thumbnail display
                img = Image.open(path)
                width, height = img.size
                img.thumbnail((250, 250))
                photo = ImageTk.PhotoImage(img)
                self.photo_images.append(photo)

                # Setup image label with cursor and click-to-zoom event
                lbl_img = tk.Label(frame, image=photo, cursor="hand2")
                lbl_img.pack(pady=5)
                # NEW: Bind left mouse click to the zoom function
                lbl_img.bind("<Button-1>", lambda e, p=path: self.zoom_image(p))

                # Information label (Name, Dimensions, Size)
                file_size_kb = os.path.getsize(path) / 1024
                info_text = f"Name: {os.path.basename(path)}\n" \
                            f"Folder: {os.path.basename(os.path.dirname(path))}\n" \
                            f"Res: {width}x{height}\n" \
                            f"Size: {file_size_kb:.1f} KB"

                lbl_info = tk.Label(frame, text=info_text, justify=tk.LEFT, wraplength=230)
                lbl_info.pack(pady=5)

                # Default logic: Keep the first one (largest file size), check the rest for deletion
                var = tk.BooleanVar(value=(i != 0))
                chk = tk.Checkbutton(frame, text="Mark for Deletion", variable=var, fg="red",
                                     font=("Arial", 10, "bold"))
                chk.pack(pady=5)

                self.checkbox_vars.append((path, var))

            except Exception as e:
                tk.Label(frame, text=f"Error loading:\n{os.path.basename(path)}").pack()

            col += 1
            if col >= max_cols:
                col = 0
                row += 1

    # NEW: Function to display a larger version of the image
    def zoom_image(self, path):
        """Opens a new window to view the image in a larger resolution."""
        top = tk.Toplevel(self.master)
        top.title(f"Viewing: {os.path.basename(path)}")
        top.geometry("800x800")

        try:
            img = Image.open(path)
            # Resize image so it fits within 800x800 but keeps its aspect ratio
            img.thumbnail((800, 800))
            photo = ImageTk.PhotoImage(img)

            lbl = tk.Label(top, image=photo)
            lbl.image = photo  # Keep reference to prevent garbage collection
            lbl.pack(expand=True, fill=tk.BOTH)
        except Exception as e:
            tk.Label(top, text=f"Error loading full image:\n{e}").pack()

    # NEW: Function to automatically delete all duplicates in the remaining groups
    def auto_delete_all(self):
        """Automatically processes the current and ALL remaining groups in the background."""
        msg = ("Are you sure you want to AUTO-DELETE all duplicates for the remaining groups?\n\n"
               "This will delete whatever is checked on this current screen, AND for all subsequent groups "
               "it will keep the largest file and automatically delete the rest.")

        if not messagebox.askyesno("Confirm Auto-Delete", msg):
            return

        deleted_count = 0

        # 1. First, process the CURRENT screen based on the checkboxes the user selected
        for path, var in self.checkbox_vars:
            if var.get():  # If checked
                try:
                    os.remove(path)
                    deleted_count += 1
                except Exception as e:
                    print(f"Failed to delete {path}: {e}")

        # 2. Then, loop through all the REMAINING groups unseen
        # Starting from current_index + 1 to the end
        for i in range(self.current_index + 1, len(self.duplicates)):
            group = self.duplicates[i]

            # Since group is pre-sorted by size, index 0 is the largest (keep).
            # Everything from index 1 onward gets deleted.
            for path in group[1:]:
                try:
                    os.remove(path)
                    deleted_count += 1
                except Exception as e:
                    print(f"Failed to delete {path}: {e}")

        messagebox.showinfo("Auto-Delete Finished",
                            f"Finished! Automatically deleted {deleted_count} duplicate images.")
        self.master.quit()

    def delete_and_next(self):
        """Deletes the selected images and moves to the next group."""
        deleted_count = 0
        for path, var in self.checkbox_vars:
            if var.get():  # If marked for deletion
                try:
                    os.remove(path)
                    print(f"Deleted: {path}")
                    deleted_count += 1
                except Exception as e:
                    print(f"Failed to delete {path}: {e}")
                    messagebox.showerror("Error", f"Failed to delete:\n{path}\nError: {e}")

        if deleted_count > 0:
            print(f"Successfully deleted {deleted_count} files.")

        self.next_group()

    def next_group(self):
        """Advances the index and loads the next set."""
        self.current_index += 1
        # Scroll back to the top
        self.canvas.yview_moveto(0)
        self.load_group()


if __name__ == "__main__":
    # Hide the main window until we finish scanning
    root = tk.Tk()
    root.withdraw()

    # Prompt the user to select the master directory
    messagebox.showinfo("Select Directory",
                        "Please select the main folder containing the images you want to deduplicate.\n\nNote: The scan will search all sub-folders as well.")
    folder_selected = filedialog.askdirectory(title="Select Folder to Scan")

    if not folder_selected:
        print("No folder selected. Exiting.")
        exit()

    # Perform the scan
    duplicate_groups = find_duplicates(folder_selected)

    if not duplicate_groups:
        messagebox.showinfo("Result", "No duplicate images were found in the selected folder.")
        exit()

    # Show the interface
    print(f"\nScan complete! Found {len(duplicate_groups)} groups of duplicate images.")
    root.deiconify()
    app = DeduplicatorApp(root, duplicate_groups)

    # Handle window close safely
    root.protocol("WM_DELETE_WINDOW", root.quit)
    root.mainloop()