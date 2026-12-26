from pathlib import Path
import tkinter as tk

from character_selection_window import GenericCharacterEditorWindow

REPO_ROOT = Path(__file__).resolve().parent


def main(character_directory=None):
    root = tk.Tk()
    root.withdraw()

    default_dir = (
        Path(character_directory)
        if character_directory
        else (REPO_ROOT / "character_sheets")
    )

    window = GenericCharacterEditorWindow(
        root,
        character_directory=str(default_dir),
    )
    window.protocol("WM_DELETE_WINDOW", root.destroy)

    root.mainloop()


if __name__ == "__main__":
    main()