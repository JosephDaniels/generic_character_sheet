import os
import tkinter as tk
from tkinter import messagebox

from generic_character_sheet import Character


class GenericCharacterApp(tk.Tk):

    TOTAL_PAGES = 6

    PAGE_TITLES = {
        1: "Basic Information",
        2: "Personal Details",
        3: "Appearance",
        4: "Personality and Background",
        5: "Origins and Standing",
        6: "Publishing and Ownership",
    }

    def __init__(
        self,
        creator_name=None,
        creator_id=None,
        save_directory=None,
    ):
        super().__init__()

        self.creator_name = creator_name
        self.creator_id = creator_id
        self.save_directory = save_directory

        self.character = None
        self.current_page = 1

        self.title("Generic Character Creator")
        self.geometry("650x750")
        self.minsize(500, 550)
        self.configure(bg="#1e1e1e")

        self.entries = {}
        self.text_boxes = {}
        self.checkboxes = {}
        self.page_frame = None
        self.button_frame = None
        self._active_canvas = None

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.create_page()

    def _on_close(self):
        self._unbind_mousewheel()
        self.destroy()

    def _unbind_mousewheel(self):
        try:
            self.unbind_all("<MouseWheel>")
        except tk.TclError:
            pass

    # --------------------------------------------------
    # PAGE MANAGEMENT
    # --------------------------------------------------

    def create_page(self):
        self._unbind_mousewheel()
        self._active_canvas = None

        if self.page_frame and self.page_frame.winfo_exists():
            self.page_frame.destroy()

        self.page_frame = tk.Frame(
            self,
            bg="#1e1e1e",
            padx=30,
            pady=20,
        )
        self.page_frame.pack(fill="both", expand=True)

        self.entries = {}
        self.text_boxes = {}
        self.checkboxes = {}

        page_builders = {
            1: self.create_basic_information_page,
            2: self.create_personal_details_page,
            3: self.create_appearance_page,
            4: self.create_personality_background_page,
            5: self.create_origins_standing_page,
            6: self.create_publishing_ownership_page,
        }
        page_builders[self.current_page]()

        self.populate_current_page()
        self.create_navigation()

    def _make_scrollable(self, container):
        """Wrap a scrollable frame inside container; return the inner frame."""
        canvas = tk.Canvas(container, bg="#1e1e1e", highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        inner_frame = tk.Frame(canvas, bg="#1e1e1e")

        window_id = canvas.create_window((0, 0), window=inner_frame, anchor="nw")

        inner_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(window_id, width=event.width),
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._active_canvas = canvas

        def _on_mousewheel(event):
            if self._active_canvas and self._active_canvas.winfo_exists():
                self._active_canvas.yview_scroll(
                    -1 if event.delta > 0 else 1, "units"
                )

        canvas.bind("<Enter>", lambda _e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
        canvas.bind("<Leave>", lambda _e: self._unbind_mousewheel())

        return inner_frame

    # --------------------------------------------------
    # PAGE 1: BASIC INFORMATION
    # --------------------------------------------------

    def create_basic_information_page(self):
        container = self.page_frame
        self.create_title(container, self.PAGE_TITLES[1])

        self.add_entry(container, "First Name", "first_name")
        self.add_entry(container, "Middle Name (Optional)", "middle_name")
        self.add_entry(container, "Last Name", "last_name")
        self.add_entry(container, "Preferred Name", "name")

        tk.Label(
            container,
            text=(
                "First, middle and last name form the character's "
                "government name. The preferred name is what the "
                "character actually goes by."
            ),
            bg="#1e1e1e",
            fg="#aaaaaa",
            font=("Helvetica", 9),
            wraplength=500,
            justify="left",
        ).pack(anchor="w", pady=10)

    def populate_basic_information(self):
        if not self.character:
            return
        self.entries["first_name"].insert(0, self.character.first_name)
        self.entries["middle_name"].insert(0, self.character.middle_name)
        self.entries["last_name"].insert(0, self.character.last_name)
        self.entries["name"].insert(0, self.character.name)

    def collect_basic_information(self):
        first_name = self.entries["first_name"].get().strip()
        middle_name = self.entries["middle_name"].get().strip()
        last_name = self.entries["last_name"].get().strip()
        name = self.entries["name"].get().strip()

        for field, label in (
            (first_name, "first name"),
            (last_name, "last name"),
            (name, "preferred name"),
        ):
            if not field:
                messagebox.showwarning(
                    "Missing Information",
                    f"Please enter a {label}.",
                    parent=self,
                )
                return False

        full_name = " ".join(p for p in (first_name, middle_name, last_name) if p)

        if self.character is None:
            self.character = Character(
                name=name,
                first_name=first_name,
                middle_name=middle_name,
                last_name=last_name,
                full_name=full_name,
                creator_name=self.creator_name or "",
                discord_username="",
                owner_id=self.creator_id,
            )
        else:
            self.character.name = name
            self.character.first_name = first_name
            self.character.middle_name = middle_name
            self.character.last_name = last_name
            self.character.full_name = full_name

        return True

    # --------------------------------------------------
    # PAGE 2: PERSONAL DETAILS
    # --------------------------------------------------

    def create_personal_details_page(self):
        container = self.page_frame
        self.create_title(container, self.PAGE_TITLES[2])

        inner = self._make_scrollable(container)

        self.add_entry(inner, "Age", "age")
        self.add_entry(inner, "Gender (Optional)", "gender")
        self.add_entry(inner, "Pronouns (Optional)", "pronouns")
        self.add_entry(inner, "Species / Ancestry", "species")
        self.add_entry(inner, "Hometown", "hometown")

    def populate_personal_details(self):
        if not self.character:
            return
        char = self.character
        age = char.age
        self.entries["age"].insert(0, "" if age is None else str(age))
        for key in ("gender", "pronouns", "species", "hometown"):
            self.entries[key].insert(0, getattr(char, key, "") or "")

    def collect_personal_details(self):
        if self.character is None:
            return False

        age_text = self.entries["age"].get().strip()
        if age_text:
            try:
                age = int(age_text)
                if age < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning(
                    "Invalid Age",
                    "Age must be a non-negative whole number.",
                    parent=self,
                )
                return False
            self.character.age = age
        else:
            self.character.age = None

        self.character.gender = self.entries["gender"].get().strip()
        self.character.pronouns = self.entries["pronouns"].get().strip()
        self.character.species = self.entries["species"].get().strip()
        self.character.hometown = self.entries["hometown"].get().strip()

        return True

    # --------------------------------------------------
    # PAGE 3: APPEARANCE
    # --------------------------------------------------

    def create_appearance_page(self):
        container = self.page_frame
        self.create_title(container, self.PAGE_TITLES[3])

        inner = self._make_scrollable(container)

        self.add_text_box(inner, "Physical Description", "description", height=3)
        self.add_entry(inner, "Hair Colour", "hair_colour")
        self.add_entry(inner, "Eye Colour", "eye_colour")
        self.add_entry(inner, "Skin Colour", "skin_colour")
        self.add_entry(inner, "Height", "height")
        self.add_entry(inner, "Weight", "weight")
        self.add_entry(inner, "Build", "build")
        self.add_text_box(inner, "Notable Marks", "notable_marks", height=3)
        self.add_entry(inner, "Portrait (path or URL)", "portrait")

    def populate_appearance(self):
        if not self.character:
            return
        char = self.character
        for key in (
            "hair_colour",
            "eye_colour",
            "skin_colour",
            "height",
            "weight",
            "build",
            "portrait",
        ):
            value = getattr(char, key, "")
            self.entries[key].insert(0, "" if value is None else str(value))
        for key in ("description", "notable_marks"):
            self.text_boxes[key].insert("1.0", getattr(char, key, "") or "")

    def collect_appearance(self):
        if self.character is None:
            return False
        char = self.character
        char.description = self.text_boxes["description"].get("1.0", "end-1c").strip()
        char.hair_colour = self.entries["hair_colour"].get().strip()
        char.eye_colour = self.entries["eye_colour"].get().strip()
        char.skin_colour = self.entries["skin_colour"].get().strip()
        char.height = self.entries["height"].get().strip()
        char.weight = self.entries["weight"].get().strip()
        char.build = self.entries["build"].get().strip()
        char.notable_marks = self.text_boxes["notable_marks"].get("1.0", "end-1c").strip()
        char.portrait = self.entries["portrait"].get().strip()
        return True

    # --------------------------------------------------
    # PAGE 4: PERSONALITY AND BACKGROUND
    # --------------------------------------------------

    def create_personality_background_page(self):
        container = self.page_frame
        self.create_title(container, self.PAGE_TITLES[4])

        inner = self._make_scrollable(container)

        self.add_text_box(inner, "Personality", "personality", height=4)
        self.add_text_box(inner, "Background", "background", height=4)
        self.add_text_box(inner, "Beliefs", "beliefs", height=4)
        self.add_text_box(inner, "History", "history", height=5)
        self.add_text_box(inner, "Journal", "journal", height=4)
        self.add_text_box(inner, "Notes", "notes", height=4)

    def populate_personality_background(self):
        if not self.character:
            return
        char = self.character
        for key in ("personality", "background", "beliefs", "history", "journal", "notes"):
            self.text_boxes[key].insert("1.0", getattr(char, key, "") or "")

    def collect_personality_background(self):
        if self.character is None:
            return False
        char = self.character
        for key in ("personality", "background", "beliefs", "history", "journal", "notes"):
            setattr(
                char,
                key,
                self.text_boxes[key].get("1.0", "end-1c").strip(),
            )
        return True

    # --------------------------------------------------
    # PAGE 5: ORIGINS AND STANDING
    # --------------------------------------------------

    def create_origins_standing_page(self):
        container = self.page_frame
        self.create_title(container, self.PAGE_TITLES[5])

        inner = self._make_scrollable(container)

        self.add_text_box(inner, "Aliases (one per line)", "aliases", height=3)
        self.add_text_box(inner, "Affiliations (one per line)", "affiliations", height=3)
        self.add_text_box(inner, "Titles (one per line)", "titles", height=3)
        self.add_text_box(inner, "Languages (one per line)", "languages", height=3)
        self.add_entry(inner, "Campaign", "campaign")
        self.add_entry(inner, "Tags (comma-separated)", "tags")

    def populate_origins_standing(self):
        if not self.character:
            return
        char = self.character
        for key in ("aliases", "affiliations", "titles", "languages"):
            self.text_boxes[key].insert("1.0", "\n".join(getattr(char, key, []) or []))
        self.entries["campaign"].insert(0, char.campaign or "")
        self.entries["tags"].insert(0, ", ".join(char.tags or []))

    def collect_origins_standing(self):
        if self.character is None:
            return False
        char = self.character
        for key in ("aliases", "affiliations", "titles", "languages"):
            raw = self.text_boxes[key].get("1.0", "end-1c")
            setattr(char, key, [line.strip() for line in raw.splitlines() if line.strip()])
        char.campaign = self.entries["campaign"].get().strip()
        tags_raw = self.entries["tags"].get().strip()
        char.tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
        return True

    # --------------------------------------------------
    # PAGE 6: PUBLISHING AND OWNERSHIP
    # --------------------------------------------------

    def create_publishing_ownership_page(self):
        container = self.page_frame
        self.create_title(container, self.PAGE_TITLES[6])

        inner = self._make_scrollable(container)

        self.create_section(inner, "Availability")
        self.add_checkbox(inner, "Playable", "playable")
        self.add_checkbox(inner, "Publicly Visible", "is_public")
        self.add_checkbox(inner, "Adoptable", "adoptable")

        self.create_section(inner, "Ownership")
        self.add_entry(inner, "Creator Name", "creator_name")
        self.add_entry(inner, "Discord Username", "discord_username")

    def populate_publishing_ownership(self):
        if not self.character:
            return
        char = self.character
        self.checkboxes["playable"].set(bool(char.playable))
        self.checkboxes["is_public"].set(bool(char.is_public))
        self.checkboxes["adoptable"].set(bool(char.adoptable))
        self.entries["creator_name"].insert(
            0, char.creator_name or self.creator_name or ""
        )
        self.entries["discord_username"].insert(0, char.discord_username or "")

    def collect_publishing_ownership(self):
        if self.character is None:
            return False
        char = self.character
        char.playable = bool(self.checkboxes["playable"].get())
        char.is_public = bool(self.checkboxes["is_public"].get())
        char.adoptable = bool(self.checkboxes["adoptable"].get())
        char.creator_name = self.entries["creator_name"].get().strip()
        char.discord_username = self.entries["discord_username"].get().strip()
        return True

    # --------------------------------------------------
    # POPULATE / COLLECT DISPATCH
    # --------------------------------------------------

    def populate_current_page(self):
        populators = {
            1: self.populate_basic_information,
            2: self.populate_personal_details,
            3: self.populate_appearance,
            4: self.populate_personality_background,
            5: self.populate_origins_standing,
            6: self.populate_publishing_ownership,
        }
        populators[self.current_page]()

    def collect_current_page(self):
        collectors = {
            1: self.collect_basic_information,
            2: self.collect_personal_details,
            3: self.collect_appearance,
            4: self.collect_personality_background,
            5: self.collect_origins_standing,
            6: self.collect_publishing_ownership,
        }
        return collectors[self.current_page]()

    # --------------------------------------------------
    # NAVIGATION
    # --------------------------------------------------

    def create_navigation(self):
        if self.button_frame and self.button_frame.winfo_exists():
            self.button_frame.destroy()

        self.button_frame = tk.Frame(self, bg="#1e1e1e")
        self.button_frame.pack(side="bottom", fill="x", pady=10)

        tk.Button(
            self.button_frame,
            text="Save and Finish",
            command=self.save_and_finish,
        ).pack(side="left", padx=10)

        if self.current_page > 1:
            tk.Button(
                self.button_frame,
                text="Back",
                command=self.back_page,
            ).pack(side="left", padx=10)

        if self.current_page < self.TOTAL_PAGES:
            tk.Button(
                self.button_frame,
                text="Continue",
                command=self.continue_page,
            ).pack(side="left", padx=10)

        tk.Button(
            self.button_frame,
            text="Exit",
            command=self._on_close,
        ).pack(side="right", padx=10)

        tk.Label(
            self.button_frame,
            text=f"Page {self.current_page} of {self.TOTAL_PAGES}",
            bg="#1e1e1e",
            fg="#aaaaaa",
            font=("Helvetica", 9),
        ).pack(side="right", padx=10)

    def continue_page(self):
        if self.current_page == 1:
            if not self.collect_basic_information():
                return
        else:
            if not self.collect_current_page():
                return
        if self.current_page < self.TOTAL_PAGES:
            self.current_page += 1
            self.create_page()

    def back_page(self):
        if self.current_page == 1:
            return
        self.collect_current_page()
        self.current_page -= 1
        self.create_page()

    # --------------------------------------------------
    # FORM HELPERS
    # --------------------------------------------------

    def create_title(self, parent, title):
        tk.Label(
            parent,
            text=title,
            font=("Helvetica", 20, "bold"),
            bg="#1e1e1e",
            fg="white",
        ).pack(anchor="w", pady=(0, 20))

    def create_section(self, parent, title):
        tk.Label(
            parent,
            text=title,
            font=("Helvetica", 13, "bold"),
            bg="#1e1e1e",
            fg="#ff4444",
            anchor="w",
        ).pack(fill="x", pady=(15, 6))

    def add_entry(self, parent, label, key):
        tk.Label(parent, text=label, bg="#1e1e1e", fg="white", anchor="w").pack(
            fill="x", pady=(5, 2)
        )
        entry = tk.Entry(
            parent,
            font=("Helvetica", 11),
            bg="#333333",
            fg="white",
            insertbackground="white",
        )
        entry.pack(fill="x", pady=(0, 6))
        self.entries[key] = entry

    def add_text_box(self, parent, label, key, height=4):
        tk.Label(parent, text=label, bg="#1e1e1e", fg="white", anchor="w").pack(
            fill="x", pady=(5, 2)
        )
        text_box = tk.Text(
            parent,
            height=height,
            font=("Helvetica", 10),
            wrap="word",
            bg="#333333",
            fg="white",
            insertbackground="white",
        )
        text_box.pack(fill="x", pady=(0, 6))
        self.text_boxes[key] = text_box

    def add_checkbox(self, parent, label, key):
        variable = tk.BooleanVar(value=False)
        checkbox = tk.Checkbutton(
            parent,
            text=label,
            variable=variable,
            bg="#1e1e1e",
            fg="white",
            activebackground="#1e1e1e",
            activeforeground="white",
            selectcolor="#333333",
            anchor="w",
        )
        checkbox.pack(fill="x", pady=(2, 4))
        self.checkboxes[key] = variable

    # --------------------------------------------------
    # SAVE
    # --------------------------------------------------

    def save_and_finish(self):
        if not self.collect_current_page():
            return

        if self.character is None:
            return

        if not self.save_character():
            return

        messagebox.showinfo(
            "Character Created",
            f"{self.character.display_name} has been created successfully!",
            parent=self,
        )
        self._on_close()

    def save_character(self):
        # Filenames use the government name: FIRSTNAME_MIDDLENAME_LASTNAME.
        # Government names are stable (preferred names can change), so the
        # file keeps the same name for its whole life.
        parts = [
            p for p in (
                self.character.first_name,
                self.character.middle_name,
                self.character.last_name,
            )
            if p
        ]
        base_name = "_".join(parts)

        invalid_characters = '<>:"/\\|?*'

        if not base_name:
            messagebox.showerror(
                "Missing Name",
                "The character has no government name to build a filename from.",
                parent=self,
            )
            return False

        if any(char in base_name for char in invalid_characters):
            messagebox.showerror(
                "Invalid Character Name",
                "The government name contains characters that cannot be "
                'used in a filename:\n\n< > : " / \\ | ? *',
                parent=self,
            )
            return False

        save_directory = self.save_directory or os.path.join(
            os.getcwd(), "character_sheets"
        )
        os.makedirs(save_directory, exist_ok=True)

        file_name = base_name
        counter = 2
        file_path = os.path.join(save_directory, f"{file_name}.json")

        while os.path.exists(file_path):
            file_name = f"{base_name}_{counter}"
            file_path = os.path.join(save_directory, f"{file_name}.json")
            counter += 1

        try:
            self.character.save_to_json(file_path)
        except (OSError, TypeError, ValueError) as error:
            messagebox.showerror(
                "Save Failed",
                f"Could not save the character:\n\n{error}",
                parent=self,
            )
            return False

        return True


# Backwards-compatible alias if another module still imports GenericCharacterWindow.
GenericCharacterWindow = GenericCharacterApp


def main():
    app = GenericCharacterApp()
    app.mainloop()


if __name__ == "__main__":
    main()