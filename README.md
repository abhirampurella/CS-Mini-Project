# File Integrity Monitor — Cybersecurity Mini Project

## Run in VS Code
1. Extract this ZIP file.
2. Open the `File_Integrity_Monitor` folder in VS Code.
3. Open `main.py`.
4. Run `python main.py` in the VS Code terminal. If needed on Windows, use `py main.py`.
5. No pip packages are required. Python 3.9+ is recommended.

## Demonstration for your teacher
1. Click **Choose Folder** and select the included `demo_files` folder.
2. Click **Create Baseline**.
3. Open `demo_files/sample.txt` in VS Code, add a line, and save it.
4. Return to the app and click **Scan for Changes**. The file should show `MODIFIED`.
5. Add a new file to `demo_files` and scan: it should show `ADDED`.
6. Delete that new file and scan: it should show `DELETED`.

## How it works
The app calculates a SHA-256 hash for every file and stores the relative file path and hash in `baseline.json`. A later scan compares current hashes and paths with the saved baseline:
- Same path and hash = UNCHANGED
- Same path, different hash = MODIFIED
- Only in current scan = ADDED
- Only in baseline = DELETED

