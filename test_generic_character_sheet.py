import tempfile
import unittest
import os

from generic_character_sheet import Character


class TestGenericCharacter(unittest.TestCase):
    def test_defaults_and_id(self):
        char = Character()
        self.assertTrue(char.character_id)
        self.assertEqual(char.name, "")
        self.assertEqual(char.aliases, [])
        self.assertEqual(char.tags, [])
        self.assertTrue(char.playable)
        self.assertFalse(char.is_public)
        self.assertFalse(char.adoptable)

    def test_positional_and_keyword_name(self):
        char_pos = Character("Aria")
        self.assertEqual(char_pos.name, "Aria")
        self.assertEqual(char_pos.display_name, "Aria")

        char_kw = Character(name="Bram", first_name="Bram", last_name="Vane")
        self.assertEqual(char_kw.name, "Bram")
        self.assertEqual(char_kw.last_name, "Vane")

    def test_aliases_normalisation_and_british_fields(self):
        char = Character(
            aliases="The Ghost",
            hair_colour="Silver",
            eye_colour="Violet",
            skin_colour="Pale",
            description="Tall ranger",
            history="Former scout",
        )
        self.assertEqual(char.aliases, ["The Ghost"])
        self.assertEqual(char.hair_colour, "Silver")
        self.assertEqual(char.eye_colour, "Violet")
        self.assertEqual(char.skin_colour, "Pale")
        self.assertEqual(char.description, "Tall ranger")
        self.assertEqual(char.history, "Former scout")

    def test_from_dict_ignores_unknown_by_default_and_strict_mode(self):
        payload = {
            "name": "Kael",
            "hair_colour": "Auburn",
            "strength": 18,  # ruleset-specific field
        }
        char = Character.from_dict(payload)
        self.assertEqual(char.name, "Kael")
        self.assertEqual(char.hair_colour, "Auburn")
        self.assertFalse(hasattr(char, "strength"))

        with self.assertRaises(ValueError):
            Character.from_dict(payload, strict=True)

    def test_save_and_load_roundtrip(self):
        char = Character(
            name="Lyra",
            age=27,
            gender="Female",
            hair_colour="Copper",
            eye_colour="Amber",
            skin_colour="Olive",
            tags=["npc", "merchant"],
        )
        original_modified = char.date_modified

        char.date_modified = "2000-01-01T00:00:00+00:00"

        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "lyra.json")
            char.save_to_json(path)
            self.assertTrue(os.path.exists(path))
            self.assertNotEqual(char.date_modified, "2000-01-01T00:00:00+00:00")

            loaded = Character.load_from_json(path)
            self.assertEqual(loaded.character_id, char.character_id)
            self.assertEqual(loaded.name, "Lyra")
            self.assertEqual(loaded.age, 27)
            self.assertEqual(loaded.hair_colour, "Copper")
            self.assertEqual(loaded.tags, ["npc", "merchant"])

    def test_display_name_fallbacks_and_alias_setter(self):
        char = Character(full_name="Sir Rowan")
        self.assertEqual(char.display_name, "Sir Rowan")

        char.character_name = "Rowan"
        self.assertEqual(char.name, "Rowan")


if __name__ == "__main__":
    unittest.main(verbosity=2)