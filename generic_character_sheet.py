"""
Generic character profile.

Represents a fictional character without requiring any
particular game system, ruleset, or mechanics.
"""

from datetime import date, datetime
import json
import os
import tempfile
import uuid


class Character:
    """
    Base character model using canonical field names (British spelling).
    """

    CANONICAL_FIELDS = (
        # Unique identification
        "character_id",
        # Basic information
        "name",
        "first_name",
        "middle_name",
        "last_name",
        "full_name",
        "aliases",
        # Personal details
        "age",
        "gender",
        "pronouns",
        "species",
        # Physical appearance (British spelling)
        "description",
        "hair_colour",
        "eye_colour",
        "skin_colour",
        "height",
        "weight",
        "build",
        "notable_marks",
        "portrait",
        # Personality and background
        "personality",
        "background",
        "beliefs",
        "history",
        "journal",
        "notes",
        # Origins and standing
        "hometown",
        "affiliations",
        "titles",
        # Possessions and language
        "inventory",
        "equipment",
        "languages",
        # Campaign information
        "campaign",
        "tags",
        # Availability and privacy
        "playable",
        "is_public",
        "adoptable",
        # Creator and ownership
        "creator_name",
        "discord_username",
        "owner_id",
        # Dates
        "date_created",
        "date_modified",
        "last_login",
    )

    # Fields holding one-or-many values. A bare string is wrapped
    # into a single-item list rather than split into characters.
    LIST_FIELDS = (
        "aliases",
        "affiliations",
        "titles",
        "inventory",
        "languages",
        "tags",
    )

    # Number of hex characters taken from character_id for filenames.
    FILENAME_ID_LENGTH = 8

    def __init__(self, name="", **kwargs):
        # --------------------------------------------------
        # UNIQUE IDENTIFICATION
        # --------------------------------------------------
        self.character_id = kwargs.get("character_id") or str(uuid.uuid4())

        # --------------------------------------------------
        # BASIC INFORMATION
        # --------------------------------------------------
        self.name = name if name != "" else kwargs.get("name", "")
        self.first_name = kwargs.get("first_name", "")
        self.middle_name = kwargs.get("middle_name", "")
        self.last_name = kwargs.get("last_name", "")
        self.full_name = kwargs.get("full_name", "")

        aliases = kwargs.get("aliases") or []
        if isinstance(aliases, str):
            aliases = [aliases]
        self.aliases = list(aliases)

        # --------------------------------------------------
        # PERSONAL DETAILS
        # --------------------------------------------------
        self.age = kwargs.get("age")
        self.gender = kwargs.get("gender", "")
        self.pronouns = kwargs.get("pronouns", "")
        self.species = kwargs.get("species", "")

        # --------------------------------------------------
        # PHYSICAL APPEARANCE
        # --------------------------------------------------
        self.description = kwargs.get("description", "")
        self.hair_colour = kwargs.get("hair_colour", "")
        self.eye_colour = kwargs.get("eye_colour", "")
        self.skin_colour = kwargs.get("skin_colour", "")
        self.height = kwargs.get("height") or ""
        self.weight = kwargs.get("weight") or ""
        self.build = kwargs.get("build", "")
        self.notable_marks = kwargs.get("notable_marks", "")
        self.portrait = kwargs.get("portrait", "")

        # --------------------------------------------------
        # PERSONALITY AND BACKGROUND
        # --------------------------------------------------
        self.personality = kwargs.get("personality", "")
        self.background = kwargs.get("background", "")
        self.beliefs = kwargs.get("beliefs", "")
        self.history = kwargs.get("history", "")
        self.journal = kwargs.get("journal", "")
        self.notes = kwargs.get("notes", "")

        # --------------------------------------------------
        # ORIGINS AND STANDING
        # --------------------------------------------------
        self.hometown = kwargs.get("hometown", "")

        affiliations = kwargs.get("affiliations") or []
        if isinstance(affiliations, str):
            affiliations = [affiliations]
        self.affiliations = list(affiliations)

        titles = kwargs.get("titles") or []
        if isinstance(titles, str):
            titles = [titles]
        self.titles = list(titles)

        # --------------------------------------------------
        # POSSESSIONS AND LANGUAGE
        # --------------------------------------------------
        inventory = kwargs.get("inventory") or []
        if isinstance(inventory, str):
            inventory = [inventory]
        self.inventory = list(inventory)

        self.equipment = dict(kwargs.get("equipment") or {})

        languages = kwargs.get("languages") or []
        if isinstance(languages, str):
            languages = [languages]
        self.languages = list(languages)

        # --------------------------------------------------
        # CAMPAIGN INFORMATION
        # --------------------------------------------------
        self.campaign = kwargs.get("campaign") or ""

        tags = kwargs.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        self.tags = list(tags)

        # --------------------------------------------------
        # AVAILABILITY AND PRIVACY
        # --------------------------------------------------
        self.playable = kwargs.get("playable", True)
        self.is_public = kwargs.get("is_public", False)
        self.adoptable = kwargs.get("adoptable", False)

        # --------------------------------------------------
        # CREATOR AND OWNERSHIP
        # --------------------------------------------------
        self.creator_name = kwargs.get("creator_name", "")
        self.discord_username = kwargs.get("discord_username", "")
        self.owner_id = kwargs.get("owner_id")

        # --------------------------------------------------
        # DATES
        # --------------------------------------------------
        self.date_created = kwargs.get("date_created") or str(date.today())
        self.date_modified = kwargs.get("date_modified") or self.current_timestamp()
        self.last_login = kwargs.get("last_login") or self.current_timestamp()

    # --------------------------------------------------
    # TIMESTAMP
    # --------------------------------------------------

    @staticmethod
    def current_timestamp():
        """Return the current local timestamp with timezone information."""
        return datetime.now().astimezone().isoformat(timespec="seconds")

    # --------------------------------------------------
    # SERIALISATION
    # --------------------------------------------------

    def to_dict(self):
        """Convert the character into JSON-compatible data."""
        data = {field: getattr(self, field) for field in self.CANONICAL_FIELDS}

        # Copy mutable containers so the returned data cannot
        # alias the live character.
        for field in self.LIST_FIELDS:
            data[field] = list(getattr(self, field))

        data["equipment"] = dict(self.equipment)

        return data

    @classmethod
    def from_dict(cls, data, *, strict=False):
        """
        Reconstruct a character from saved dictionary data.

        By default, unknown keys (such as ruleset-specific fields)
        are ignored so subclasses can safely share JSON files.
        Set strict=True to reject unknown keys.
        """
        if not isinstance(data, dict):
            raise TypeError("Character data must be a dictionary.")

        allowed = set(cls.CANONICAL_FIELDS)
        if strict:
            unknown = set(data) - allowed
            if unknown:
                raise ValueError(
                    f"Unknown character fields: {', '.join(sorted(unknown))}"
                )
            filtered = data
        else:
            filtered = {k: v for k, v in data.items() if k in allowed}

        return cls(**filtered)

    # --------------------------------------------------
    # FILENAME
    # --------------------------------------------------

    FILENAME_ID_LENGTH = 8

    INVALID_FILENAME_CHARACTERS = '<>:"/\\|?*'

    @property
    def filename_stem(self):
        """
        Filename stem: first_middle_last_<first 8 id chars>.

        Raises ValueError if the government name contains characters
        that cannot appear in a filename.
        """
        parts = [
            part for part in (
                self.first_name,
                self.middle_name,
                self.last_name,
            )
            if part
        ]
        stem = "_".join(parts) or self.display_name or "character"
        stem = stem.replace(" ", "_")

        invalid = [
            char for char in stem
            if char in self.INVALID_FILENAME_CHARACTERS
        ]
        if invalid:
            raise ValueError(
                "The character name contains characters that cannot be "
                "used in a filename: < > : \" / \\ | ? *"
            )

        return f"{stem}_{self.character_id[:self.FILENAME_ID_LENGTH]}"

    @property
    def default_filename(self):
        """Canonical filename including the .json extension."""
        return f"{self.filename_stem}.json"

    def default_file_path(self, directory=None):
        """
        Canonical path: <directory>/<default_filename>.

        Falls back to a "character_sheets" folder beside the current
        working directory when no directory is supplied.
        """
        directory = directory or os.path.join(os.getcwd(), "character_sheets")
        return os.path.join(directory, self.default_filename)

    @classmethod
    def _id_for_existing_file(cls, filepath):
        """Return the character_id stored in an existing JSON file, or None."""
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError):
            return None
        if isinstance(data, dict):
            return data.get("character_id")
        return None

    def _resolve_save_path(self, directory):
        """
        Pick a save path for the canonical filename scheme.

        If the target already exists and belongs to a different
        character (an 8-hex prefix collision), extend the id prefix
        until the name is unique. If it belongs to this character,
        the existing name is reused.
        """
        base_stem = self.filename_stem[: -(self.FILENAME_ID_LENGTH)]

        length = self.FILENAME_ID_LENGTH
        while True:
            stem = f"{base_stem}{self.character_id[:length]}"
            candidate = os.path.join(directory, f"{stem}.json")

            if not os.path.exists(candidate):
                return candidate

            existing_id = self._id_for_existing_file(candidate)
            if existing_id == self.character_id:
                return candidate

            length += 4
            if length >= len(self.character_id):
                return os.path.join(
                    directory,
                    f"{base_stem}{self.character_id}.json",
                )

    def save_to_json(self, filepath=None, directory=None):
        """
        Save the character atomically.

        Path resolution, in order:
          1. filepath, if given (explicit path, no collision guard)
          2. directory, if given (canonical filename + collision guard)
          3. default character_sheets directory (canonical filename + guard)

        Writes to a temporary file first, then replaces the
        original file only after the new JSON is complete.
        """
        if filepath is None:
            directory = directory or os.path.join(os.getcwd(), "character_sheets")
            os.makedirs(directory, exist_ok=True)
            filepath = self._resolve_save_path(directory)

        directory = os.path.dirname(os.path.abspath(filepath))
        os.makedirs(directory, exist_ok=True)

        new_modified_time = self.current_timestamp()
        character_data = self.to_dict()
        character_data["date_modified"] = new_modified_time

        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=directory,
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = temporary_file.name
                json.dump(
                    character_data,
                    temporary_file,
                    indent=4,
                    ensure_ascii=False,
                )
                temporary_file.flush()
                os.fsync(temporary_file.fileno())

            os.replace(temporary_path, filepath)
            self.date_modified = new_modified_time
        except Exception:
            if temporary_path and os.path.exists(temporary_path):
                os.remove(temporary_path)
            raise
    @classmethod
    def load_from_json(cls, filepath, *, strict=False):
        """Load a character from a JSON file."""
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
        return cls.from_dict(data, strict=strict)

    # --------------------------------------------------
    # CHARACTER SHEET RENDERER
    # --------------------------------------------------

    def get_character_sheet(self):
        """
        Return the character as a pretty-formatted string.

        Collects every populated field and lays it out in sections.
        Empty fields are omitted. Subclasses should override this and
        join their own section onto super().get_character_sheet().
        """
        lines = []

        def section(title):
            lines.append("")
            lines.append("=" * 60)
            lines.append(title.upper())
            lines.append("=" * 60)

        def field(label, value):
            if value is None or value == "" or value == [] or value == {}:
                return
            if isinstance(value, (list, tuple)):
                value = ", ".join(str(v) for v in value)
            lines.append(f"{label:<24}: {value}")

        def block(label, value):
            if not value:
                return
            lines.append("")
            lines.append(label.upper())
            lines.append("-" * 60)
            lines.append(str(value).strip())

        # IDENTITY
        section("Identity")
        field("Preferred Name", self.name)
        field("First Name", self.first_name)
        field("Middle Name", self.middle_name)
        field("Last Name", self.last_name)
        field("Aliases", self.aliases)
        field("Character ID", self.character_id)

        # PERSONAL DETAILS
        section("Personal Details")
        field("Age", self.age)
        field("Gender", self.gender)
        field("Pronouns", self.pronouns)
        field("Species", self.species)
        field("Hometown", self.hometown)

        # APPEARANCE
        section("Appearance")
        block("Description", self.description)
        field("Hair Colour", self.hair_colour)
        field("Eye Colour", self.eye_colour)
        field("Skin Colour", self.skin_colour)
        field("Height", self.height)
        field("Weight", self.weight)
        field("Build", self.build)
        block("Notable Marks", self.notable_marks)
        field("Portrait", self.portrait)

        # PERSONALITY AND BACKGROUND
        section("Personality and Background")
        block("Personality", self.personality)
        block("Background", self.background)
        block("Beliefs", self.beliefs)
        block("History", self.history)
        block("Journal", self.journal)
        block("Notes", self.notes)

        # ORIGINS AND STANDING
        section("Origins and Standing")
        field("Affiliations", self.affiliations)
        field("Titles", self.titles)
        field("Languages", self.languages)

        # POSSESSIONS
        if self.inventory or self.equipment:
            section("Possessions")
            field("Inventory", self.inventory)
            if self.equipment:
                for slot, item in self.equipment.items():
                    lines.append(
                        f"{slot.replace('_', ' ').title():<24}: {item}"
                    )

        # CAMPAIGN
        section("Campaign")
        field("Campaign", self.campaign)
        field("Tags", self.tags)

        # AVAILABILITY
        section("Availability")
        field("Playable", "Yes" if self.playable else "No")
        field("Public", "Yes" if self.is_public else "No")
        field("Adoptable", "Yes" if self.adoptable else "No")

        # OWNERSHIP
        section("Ownership")
        field("Creator", self.creator_name)
        field("Discord", self.discord_username)
        field("Owner ID", self.owner_id)

        # DATES
        section("Dates")
        field("Created", self.date_created)
        field("Modified", self.date_modified)
        field("Last Login", self.last_login)

        return "\n".join(lines)

    # --------------------------------------------------
    # PROPERTIES
    # --------------------------------------------------

    @property
    def display_name(self):
        return self.name or self.full_name or self.first_name

    @property
    def character_name(self):
        return self.name

    @character_name.setter
    def character_name(self, value):
        self.name = value