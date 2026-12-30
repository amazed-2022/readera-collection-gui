# Building the Windows exe

Run everything in a terminal inside the `src` folder.

## 1. Install the build tools

```bash
python -m pip install pyinstaller pillow PySide6
```

## 2. Check that it works from Python

```bash
python launcher.py
```

## 3. Build

```bash
python -m PyInstaller launcher.py --clean --noconfirm --onefile --windowed --name readera-collection --icon media/icon.png --add-data "media;media" --hidden-import mini-gui --hidden-import readera-collection-gui --exclude-module constants_local
```

Result: `src/dist/readera-collection.exe`

## 4. Check that personal settings are not included

```bash
python -m PyInstaller.utils.cliutils.archive_viewer -r -l dist/readera-collection.exe | findstr constants
```

`constants` and `constants_loader` should be listed, `constants_local` must **not** be.  
`constants.py` is included, so it should contain only dummy titles.

## 5. Test

Copy only the `.exe` to an empty folder, then:
- choose the `sample` folder in the launcher
- open both GUIs, check the icon and print a random quote
- close them, and check that no `readera-collection.exe` is left in Task Manager

## 6. Release

1. Update `CHANGELOG.md` and the version number in `README.md`
2. Commit and push everything
3. Create a new GitHub release with a new tag (e.g. `v3.1.0`) on `main`
4. Attach the `.exe` to the release, do not commit it to the repo