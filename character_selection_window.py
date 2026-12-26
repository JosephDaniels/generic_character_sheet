import os
import tkinter as tk
from tkinter import messagebox, ttk

from generic_character_sheet import Character
from character_editor_window import GenericCharacterEditor


class GenericCharacterEditorWindow(tk.Toplevel):

    def __init__(self, master, character_directory=None):
        super().__init__(master)

        self.title("Select a Generic Character")
        self.geometry("750x650")
        self.minsize(650, 500)
        self.configure(bg="#1e1e1e")

        self.character_directory = character_directory or os.path.join(
            os.getcwd(),
            "character_sheets",
        )
        os.makedirs(self.character_directory, exist_ok=True)

        self.characters = {}       # display name -> file path
        self.character_entries = []  # parallel list for the listbox
        self.selected_character = None
        self.selected_file_path = None

        self.create_widgets()
        self.load_character_list()

    # ==================================================
    # INTERFACE
    # ==================================================

    def create_widgets(self):
        main_frame = tk.Frame(self, bg="#1e1e1e", padx=15, pady=15)
        main_frame.pack(fill="both", expand=True)

        tk.Label(
            main_frame,
            text="Generic Character Editor",
            font=("Helvetica", 18, "bold"),
            bg="#1e1e1e",
            fg="white",
        ).pack(pady=(0, 15))

        selection_frame = tk.LabelFrame(
            main_frame,
            text="Saved Characters",
            font=("Helvetica", 11, "bold"),
            bg="#1e1e1e",
            fg="white",
            padx=10,
            pady=10,
        )
        selection_frame.pack(fill="x", pady=5)

        self.character_listbox = tk.Listbox(
            selection_frame,
            height=8,
            font=("Helvetica", 11),
            bg="#2b2b2b",
            fg="white",
            selectbackground="#8b0000",
            selectforeground="white",
            activestyle="none",
        )
        self.character_listbox.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            selection_frame,
            orient="vertical",
            command=self.character_listbox.yview,
        )
        scrollbar.pack(side="right", fill="y")
        self.character_listbox.configure(yscrollcommand=scrollbar.set)

        self.character_listbox.bind("<<ListboxSelect>>", self.on_character_selected)
        self.character_listbox.bind(
            "<Double-Button-1>",
            lambda _e: self.load_selected_character(),
        )

        button_frame = tk.Frame(main_frame, bg="#1e1e1e")
        button_frame.pack(fill="x", pady=10)

        tk.Button(
            button_frame,
            text="Refresh List",
            command=self.load_character_list,
            width=15,
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Load Character",
            command=self.load_selected_character,
            width=15,
        ).pack(side="left", padx=5)

        self.info_frame = tk.LabelFrame(
            main_frame,
            text="Character Information",
            font=("Helvetica", 11, "bold"),
            bg="#1e1e1e",
            fg="white",
            padx=10,
            pady=10,
        )
        self.info_frame.pack(fill="both", expand=True, pady=10)

        self.info_label = tk.Label(
            self.info_frame,
            text="Select a character to view its information.",
            font=("Helvetica", 11),
            bg="#1e1e1e",
            fg="#cccccc",
            justify="left",
            anchor="nw",
        )
        self.info_label.pack(fill="both", expand=True, anchor="nw")

    # ==================================================
    # LOAD CHARACTER LIST
    # ==================================================

    def load_character_list(self):
        self.character_listbox.delete(0, tk.END)
        self.characters.clear()
        self.character_entries = []

        if not os.path.isdir(self.character_directory):
            return

        for filename in sorted(os.listdir(self.character_directory)):
            if not filename.lower().endswith(".json"):
                continue

            file_path = os.path.join(self.character_directory, filename)

            try:
                character = Character.load_from_json(file_path)
                label = character.display_name or os.path.splitext(filename)[0]
            except Exception:
                # Unreadable JSON: fall back to the filename so the file
                # is still visible and can be investigated.
                label = os.path.splitext(filename)[0].replace("_", " ")

            # Keep labels unique in the listbox even if two characters
            # share a preferred name.
            unique_label = label
            suffix = 2
            while unique_label in self.characters:
                unique_label = f"{label} ({suffix})"
                suffix += 1

            self.characters[unique_label] = file_path
            self.character_listbox.insert(tk.END, unique_label)

        if not self.characters:
            self.info_label.configure(text="No generic characters found.")

    # ==================================================
    # CHARACTER SELECTION & PREVIEW
    # ==================================================

    def on_character_selected(self, event=None):
        selection = self.character_listbox.curselection()
        if not selection:
            return

        label = self.character_listbox.get(selection[0])
        file_path = self.characters.get(label)
        if not file_path:
            return

        self.selected_file_path = file_path

        try:
            character = Character.load_from_json(file_path)
            self.selected_character = character
            self.display_character_information(character)
        except Exception as error:
            self.info_label.configure(
                text=(
                    f"Selected character:\n\n{label}\n\n"
                    f"File:\n{file_path}\n\n"
                    f"(Could not preview details: {error})"
                )
            )

    def display_character_information(self, character):
        information = character.get_character_sheet()
        information += (
            "\n\n"
            f"File: {self.selected_file_path}\n"
        )
        self.info_label.configure(text=information)

    # ==================================================
    # OPEN EDITOR
    # ==================================================

    def load_selected_character(self):
        selection = self.character_listbox.curselection()
        if not selection:
            messagebox.showwarning(
                "No Character Selected",
                "Please select a character first.",
                parent=self,
            )
            return

        label = self.character_listbox.get(selection[0])
        file_path = self.characters.get(label)
        if not file_path:
            messagebox.showerror(
                "Load Failed",
                "Could not locate the selected character file.",
                parent=self,
            )
            return

        try:
            character = Character.load_from_json(file_path)
            self.selected_character = character
            self.selected_file_path = file_path

            editor = GenericCharacterEditor(self, character, file_path)
            self.wait_window(editor)
            self.load_character_list()
        except (OSError, ValueError, TypeError, KeyError) as error:
            messagebox.showerror(
                "Load Failed",
                f"Could not load character:\n\n{error}",
                parent=self,
            )