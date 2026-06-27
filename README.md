# Visual Image Deduplicator

A lightweight, cross-platform Python application designed to detect and remove visually identical images from your computer—even if they have different file sizes, names, dates, or are stored in different folders. 

Unlike standard file-hashers that check only exact byte matches, this tool utilizes **Perceptual Hashing (pHash)** to analyze the visual content of the photos. This means it can identify duplicates that have been resized, compressed (e.g., through WhatsApp or other messaging apps), or stripped of their metadata.

---

## Key Features

- **Visual Comparison (pHash):** Finds duplicates despite different resolutions, compression levels, or filenames.
- **Side-by-Side UI:** Displays matching groups in a grid to easily review duplicates before taking action.
- **Smart Quality Sorting:** Automatically identifies the highest-resolution/largest file size in each duplicate group and marks the lower-quality copies for deletion by default.
- **Click-to-Zoom:** Click on any thumbnail image to pop open a high-resolution preview window to inspect fine details.
- **Two Deletion Modes:**
  1. **Review Mode:** Manually verify and delete duplicates group-by-group.
  2. **Auto-Delete Mode:** A single-click feature that processes the current and all remaining groups automatically, preserving only the highest-quality image in each group.

---

## Prerequisites

Before running the application, make sure you have **Python 3** installed on your system. You will also need to install the required external libraries.

Open your terminal or command prompt and run:
```bash
pip install Pillow imagehash pyinstaller
```
# 💻Windows User Guide

**Running the Python Script**


1. Save the code as deduplicator.py on your computer.

2. Open Command Prompt (cmd) or PowerShell.

3. Navigate to the folder where you saved the file:

```cmd
cd C:\path\to\your\folder
```
4. Run the script:

```cmd
python deduplicator.py
```

**Packaging into a Standalone .exe App**


You can bundle the script into an executable so you can run it on Windows without needing the Command Prompt or python installed.

1. In your Command Prompt, run:
```cmd
pyinstaller --noconsole --onefile deduplicator.py
```

2. Once the build completes, open your script's directory.
3. Open the newly created dist folder to find deduplicator.exe.
4. You can drag this file to your desktop or pin it to your taskbar. (You can safely delete the build folder and .spec file that were created).

# 🍏 Mac User Guide

**Running the Python Script**

1. Save the code as deduplicator.py on your computer.
2. Open the Terminal app.
3. Navigate to the folder containing your script:
```Bash
cd ~/path/to/your/folder
```
4. Run the script:
```Bash
python3 deduplicator.py
```

**Packaging into a Standalone .app Bundle**

1. You can compile this Python script into a native macOS application bundle (.app).
2. Open Terminal and navigate to your script's directory.
3. Run the packaging command:
```Bash
pyinstaller --windowed deduplicator.py
```

4. Once the build finishes, open the dist folder in your script's directory.
5. You will find deduplicator.app inside. You can drag this to your Applications folder.

**Bypassing the "Unidentified Developer" Warning**
Because the app was compiled locally and is not signed with an official Apple Developer certificate, macOS Gatekeeper will block it the first time you double-click it. To bypass this:
1. Right-click (or Control-click) the deduplicator.app file.
2. Select Open from the menu.
3. A warning window will pop up. Click Open to confirm.
4. Your Mac will remember this choice, and you can double-click to open it normally in the future.

**How It Works Under the Hood**

1. **Scanning:** The program recursively walks through the selected directory and its subdirectories, gathering files with image extensions (.jpg, .jpeg, .png, .bmp, .gif, .webp).
2. **Visual Hashing:** Each image is loaded and analyzed using a Discrete Cosine Transform (DCT) perceptual hash (phash). This generates a unique visual fingerprint for the image.
3. **Grouping:** Images that generate the identical visual fingerprint are grouped together.
4. **Resolution Check:** Within each duplicate group, the files are sorted by file size (descending). The largest file (the original/best quality) is placed at index 0 and left unchecked in the review window. All smaller, lower-quality variations are automatically checked for deletion.
5. **Deduplication:** Depending on your interaction, the selected files are permanently removed from the storage device.
# License
This project is open-source and available under the MIT License.