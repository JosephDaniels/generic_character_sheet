import os
import tkinter as tk
from tkinter import messagebox


class GenericCharacterEditor(tk.Toplevel):

    def __init__(self, master, character, file_path):
        super().__init__(master)

        self.character = character
        self.file_path = file_path

        self.title("Generic Character Editor")
        self.geometry("700x750")
        self.minsize(600, 450)
        self.configure(bg="#1e1e1e")

        self.entries = {}
        self.text_boxes = {}
        self.checkboxes = {}

        self._wheel_bindtag = f"GenericEditorWheel_{id(self)}"

        self.create_layout()
        self.create_form()
        self.populate_fields()

        self.install_mousewheel_bindings(self.form_frame)
        self.install_mousewheel_bindings(self.canvas)

        self.after_idle(self.update_scroll_region)

    # --------------------------------------------------
    # MAIN LAYOUT
    # --------------------------------------------------

    def create_layout(self):
        self.canvas = tk.Canvas(
            self,
            bg="#1e1e1e",
            highlightthickness=0,
        )

        self.scrollbar = tk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview,
        )

        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.button_frame = tk.Frame(
            self,
            bg="#292929",
            height=75,
        )
        self.button_frame.pack(side="bottom", fill="x")
        self.button_frame.pack_propagate(False)

        tk.Button(
            self.button_frame,
            text="Delete Character",
            font=("Helvetica", 10, "bold"),
            command=self.delete_character,
            width=16,
            height=2,
            bg="#8b2222",
            fg="white",
            activebackground="#aa3333",
            activeforeground="white",
        ).pack(side="left", padx=10, pady=10)

        tk.Button(
            self.button_frame,
            text="Save Changes",
            font=("Helvetica", 11, "bold"),
            command=self.save_changes,
            width=18,
            height=2,
        ).pack(side="left", padx=20, pady=10)

        tk.Button(
            self.button_frame,
            text="Cancel",
            font=("Helvetica", 11),
            command=self.cancel_editing,
            width=16,
            height=2,
        ).pack(side="right", padx=20, pady=10)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="top", fill="both", expand=True)

        self.form_frame = tk.Frame(
            self.canvas,
            bg="#1e1e1e",
            padx=20,
            pady=15,
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.form_frame,
            anchor="nw",
        )

        self.form_frame.bind("<Configure>", self.update_scroll_region)
        self.canvas.bind("<Configure>", self.resize_form)

    # --------------------------------------------------
    # SCROLLING
    # --------------------------------------------------

    def resize_form(self, event):
        try:
            self.canvas.itemconfigure(self.canvas_window, width=event.width)
            self.update_scroll_region()
        except tk.TclError:
            pass

    def update_scroll_region(self, event=None):
        try:
            self.update_idletasks()
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        except tk.TclError:
            pass

    def install_mousewheel_bindings(self, widget):
        tags = list(widget.bindtags())

        if self._wheel_bindtag not in tags:
            tags.insert(0, self._wheel_bindtag)
            widget.bindtags(tuple(tags))

        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_class(self._wheel_bindtag, sequence, self.mousewheel_scroll)

        for child in widget.winfo_children():
            self.install_mousewheel_bindings(child)

    def mousewheel_scroll(self, event):
        if event.num == 4:
            direction = -1
        elif event.num == 5:
            direction = 1
        else:
            direction = -int(event.delta / 120)
            if direction == 0:
                direction = -1 if event.delta > 0 else 1

        self.canvas.yview_scroll(direction, "units")
        return "break"

    # --------------------------------------------------
    # FORM
    # --------------------------------------------------

    def create_form(self):
        container = self.form_frame

        # BASIC INFORMATION
        self.create_section(container, "Basic Information")
        self.create_entry(container, "Preferred Name", "name")
        self.create_entry(container, "First Name", "first_name")
        self.create_entry(container, "Middle Name", "middle_name")
        self.create_entry(container, "Last Name", "last_name")

        # ALIASES
        self.create_section(container, "Aliases")
        self.create_text_box(container, "Alternative Names (one per line)", "aliases", height=4)

        # PERSONAL DETAILS
        self.create_section(container, "Personal Details")
        self.create_entry(container, "Age", "age")
        self.create_entry(container, "Gender (Optional)", "gender")
        self.create_entry(container, "Pronouns (Optional)", "pronouns")
        self.create_entry(container, "Species / Ancestry", "species")
        self.create_entry(container, "Hometown", "hometown")

        # APPEARANCE
        self.create_section(container, "Appearance")
        self.create_text_box(container, "Physical Description", "description", height=3)
        self.create_entry(container, "Hair Colour", "hair_colour")
        self.create_entry(container, "Eye Colour", "eye_colour")
        self.create_entry(container, "Skin Colour", "skin_colour")
        self.create_entry(container, "Height", "height")
        self.create_entry(container, "Weight", "weight")
        self.create_entry(container, "Build", "build")
        self.create_text_box(container, "Notable Marks", "notable_marks", height=3)
        self.create_entry(container, "Portrait (path or URL)", "portrait")

        # PERSONALITY AND BACKGROUND
        self.create_section(container, "Personality and Background")
        self.create_text_box(container, "Personality", "personality", height=3)
        self.create_text_box(container, "Background", "background", height=4)
        self.create_text_box(container, "Beliefs", "beliefs", height=3)
        self.create_text_box(container, "History", "history", height=5)
        self.create_text_box(container, "Journal", "journal", height=4)
        self.create_text_box(container, "Notes", "notes", height=4)

        # ORIGINS AND STANDING
        self.create_section(container, "Origins and Standing")
        self.create_text_box(container, "Affiliations (one per line)", "affiliations", height=3)
        self.create_text_box(container, "Titles (one per line)", "titles", height=3)
        self.create_text_box(container, "Languages (one per line)", "languages", height=3)

        # CAMPAIGN AND TAGS
        self.create_section(container, "Campaign and Tags")
        self.create_entry(container, "Campaign", "campaign")
        self.create_entry(container, "Tags (comma-separated)", "tags")

        # AVAILABILITY AND OWNERSHIP
        self.create_section(container, "Availability")
        self.create_checkbox(container, "Playable", "playable")
        self.create_checkbox(container, "Publicly Visible", "is_public")
        self.create_checkbox(container, "Adoptable", "adoptable")

        self.create_section(container, "Ownership")
        self.create_entry(container, "Creator Name", "creator_name")
        self.create_entry(container, "Discord Username", "discord_username")

        tk.Frame(container, bg="#1e1e1e", height=30).pack(fill="x")

    # --------------------------------------------------
    # UI HELPERS
    # --------------------------------------------------

    def create_section(self, parent, title):
        tk.Label(
            parent,
            text=title,
            font=("Helvetica", 13, "bold"),
            fg="#ff4444",
            bg="#1e1e1e",
            anchor="w",
        ).pack(fill="x", pady=(12, 5))

    def create_entry(self, parent, label, key):
        tk.Label(parent, text=label, fg="white", bg="#1e1e1e", anchor="w").pack(fill="x")
        entry = tk.Entry(
            parent,
            font=("Helvetica", 10),
            bg="#333333",
            fg="white",
            insertbackground="white",
        )
        entry.pack(fill="x", pady=(0, 7))
        self.entries[key] = entry

    def create_text_box(self, parent, label, key, height=4):
        tk.Label(parent, text=label, fg="white", bg="#1e1e1e", anchor="w").pack(fill="x")
        text_box = tk.Text(
            parent,
            height=height,
            font=("Helvetica", 10),
            wrap="word",
            bg="#333333",
            fg="white",
            insertbackground="white",
        )
        text_box.pack(fill="x", pady=(0, 7))
        self.text_boxes[key] = text_box

    def create_checkbox(self, parent, label, key):
        variable = tk.BooleanVar()
        tk.Checkbutton(
            parent,
            text=label,
            variable=variable,
            fg="white",
            bg="#1e1e1e",
            selectcolor="#333333",
            activebackground="#1e1e1e",
            activeforeground="white",
        ).pack(anchor="w")
        self.checkboxes[key] = variable

    # --------------------------------------------------
    # POPULATE FIELDS
    # --------------------------------------------------

    def populate_fields(self):
        character = self.character

        entry_fields = (
            "name",
            "first_name",
            "middle_name",
            "last_name",
            "gender",
            "pronouns",
            "species",
            "hometown",
            "hair_colour",
            "eye_colour",
            "skin_colour",
            "height",
            "weight",
            "build",
            "portrait",
            "age",
            "campaign",
            "creator_name",
            "discord_username",
        )

        for key in entry_fields:
            value = getattr(character, key, "")
            self.entries[key].insert(0, "" if value is None else str(value))

        for key in ("aliases", "affiliations", "titles", "languages"):
            values = getattr(character, key, []) or []
            self.text_boxes[key].insert("1.0", "\n".join(values))

        text_fields = (
            "description",
            "notable_marks",
            "personality",
            "background",
            "beliefs",
            "history",
            "journal",
            "notes",
        )
        for key in text_fields:
            value = getattr(character, key, "") or ""
            self.text_boxes[key].insert("1.0", str(value))

        self.entries["tags"].insert(0, ", ".join(character.tags or []))

        self.checkboxes["playable"].set(bool(character.playable))
        self.checkboxes["is_public"].set(bool(character.is_public))
        self.checkboxes["adoptable"].set(bool(character.adoptable))

    # --------------------------------------------------
    # CANCEL / DELETE / SAVE
    # --------------------------------------------------

    def cancel_editing(self):
        self.destroy()

    def delete_character(self):
        character_name = self.character.display_name

        confirm = messagebox.askyesno(
            "Delete Character",
            (
                f"Are you sure you want to permanently delete "
                f"{character_name}?\n\n"
                "This action cannot be undone."
            ),
            parent=self,
        )
        if not confirm:
            return

        try:
            os.remove(self.file_path)
        except FileNotFoundError:
            messagebox.showerror("Delete Failed", "The character file could not be found.", parent=self)
            return
        except OSError as error:
            messagebox.showerror("Delete Failed", f"Could not delete character:\n\n{error}", parent=self)
            return

        messagebox.showinfo("Character Deleted", f"{character_name} has been deleted.", parent=self)
        self.destroy()

    def save_changes(self):
        character = self.character

        preferred_name = self.entries["name"].get().strip()
        first_name = self.entries["first_name"].get().strip()
        last_name = self.entries["last_name"].get().strip()

        if not first_name or not last_name:
            messagebox.showwarning(
                "Missing Information",
                "First Name and Last Name are required.",
                parent=self,
            )
            return

        if not preferred_name:
            messagebox.showwarning(
                "Missing Information",
                "Preferred Name is required.",
                parent=self,
            )
            return

        character.name = preferred_name
        character.first_name = first_name
        character.middle_name = self.entries["middle_name"].get().strip()
        character.last_name = last_name

        character.full_name = " ".join(
            part
            for part in (
                character.first_name,
                character.middle_name,
                character.last_name,
            )
            if part
        )

        for key in ("aliases", "affiliations", "titles", "languages"):
            raw = self.text_boxes[key].get("1.0", "end-1c")
            setattr(
                character,
                key,
                [line.strip() for line in raw.splitlines() if line.strip()],
            )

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
                return
            character.age = age
        else:
            character.age = None

        for key in (
            "gender",
            "pronouns",
            "species",
            "hometown",
            "hair_colour",
            "eye_colour",
            "skin_colour",
            "height",
            "weight",
            "build",
            "portrait",
            "campaign",
            "creator_name",
            "discord_username",
        ):
            setattr(character, key, self.entries[key].get().strip())

        for key in (
            "description",
            "notable_marks",
            "personality",
            "background",
            "beliefs",
            "history",
            "journal",
            "notes",
        ):
            setattr(
                character,
                key,
                self.text_boxes[key].get("1.0", "end-1c").strip(),
            )

        tags_text = self.entries["tags"].get().strip()
        character.tags = [tag.strip() for tag in tags_text.split(",") if tag.strip()]

        character.playable = bool(self.checkboxes["playable"].get())
        character.is_public = bool(self.checkboxes["is_public"].get())
        character.adoptable = bool(self.checkboxes["adoptable"].get())

        try:
            character.save_to_json(self.file_path)
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror(
                "Save Failed",
                f"Could not save character:\n\n{error}",
                parent=self,
            )
            return

        messagebox.showinfo(
            "Character Saved",
            f"{character.display_name} has been updated!",
            parent=self,
        )
        self.destroy()

    # --------------------------------------------------
    # CLEANUP
    # --------------------------------------------------

    def destroy(self):
        try:
            self.unbind_class(self._wheel_bindtag, "<MouseWheel>")
            self.unbind_class(self._wheel_bindtag, "<Button-4>")
            self.unbind_class(self._wheel_bindtag, "<Button-5>")
        except (AttributeError, tk.TclError):
            pass

        super().destroy()