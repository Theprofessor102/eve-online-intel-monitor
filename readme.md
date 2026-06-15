# EVE Online Intel Monitor

A clean floating window that displays intel from your EVE Online chat channels.

### What It Does
This program reads your EVE chatlog files and displays all intel messages in a separate, always-on-top window. 

**Main Benefit:** You only need to have the Intel channel open on **one** character. All your other EVE clients can stay clean and uncluttered.

### First Time Setup
1. Run the installer (`Start_EveOnlineIntel.exe`)
2. Launch the program
3. When prompted, select your EVE chatlogs folder:
   - Typical location: `Documents\EVE\logs\Chatlogs`

### Screenshots
*(Add your screenshots in a `screenshots` folder in the repository)*

### Important Notes
- The Intel channel must remain open in at least one of your EVE clients (it can be minimized)
- The program creates a `config.ini` file that stores your chatlog folder location
- If you uninstall and reinstall, you may need to delete `config.ini` to trigger the folder picker again

### Running from Source Code
```bash
python eveonlineintel.py

Created by
Jim Barone (Evildoomer)
June 14, 2026

