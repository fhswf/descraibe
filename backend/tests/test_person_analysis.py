"""Tests for person context generation used by the AD pipeline."""


class TestPersonsContext:
    """Tests for _build_persons_context function."""

    def test_empty_persons_df(self):
        from backend.pipeline.gpt_description import _build_persons_context
        import pandas as pd

        result = _build_persons_context(None, 0.0, 10.0)
        assert result == ""

        result = _build_persons_context(pd.DataFrame(), 0.0, 10.0)
        assert result == ""

    def test_persons_in_slot(self):
        from backend.pipeline.gpt_description import _build_persons_context
        import pandas as pd

        persons_df = pd.DataFrame([
            {
                "person_id": 1,
                "name": "Maria",
                "function": "Moderatorin",
                "first_seen_ts": 5.0,
                "last_seen_ts": 15.0,
                "appearances": '[{"start_s": 5.0, "end_s": 15.0}]',
                "description": "Maria trägt ein blaues Oberteil.",
                "attributes": {"hair_color": "braun"},
            },
            {
                "person_id": 2,
                "name": "Hans",
                "first_seen_ts": 20.0,
                "last_seen_ts": 30.0,
                "description": "Hans trägt eine schwarze Jacke.",
            },
        ])

        # Slot 0-10 should include Maria (first_seen=5, last_seen=15)
        result = _build_persons_context(persons_df, 0.0, 10.0)
        assert "Maria" in result
        assert "Hans" not in result
        assert "ERSTES SICHTBARES AUFTRETEN" in result
        assert "blaues Oberteil" not in result
        assert "hair_color" not in result and "braun" not in result
        assert "Moderatorin" in result
        assert result == "\n### Personen im Slot\n- Maria [ERSTES SICHTBARES AUFTRETEN]; angegebene Funktion: Moderatorin"

    def test_uses_actual_appearance_intervals_instead_of_first_last_envelope(self):
        from backend.pipeline.gpt_description import _build_persons_context
        import pandas as pd

        persons_df = pd.DataFrame([{
            "person_id": 1,
            "name": "Maria",
            "first_seen_ts": 0.0,
            "last_seen_ts": 30.0,
            "appearances": '[{"start_s": 0.0, "end_s": 2.0}, {"start_s": 28.0, "end_s": 30.0}]',
        }])

        assert _build_persons_context(persons_df, 10.0, 20.0) == ""
        assert "Maria" in _build_persons_context(persons_df, 0.0, 1.0)

    def test_persons_first_vs_subsequent_mention(self):
        from backend.pipeline.gpt_description import _build_persons_context
        import pandas as pd

        persons_df = pd.DataFrame([
            {
                "person_id": 1,
                "name": "Maria",
                "first_seen_ts": 5.0,
                "last_seen_ts": 15.0,
                "description": "Maria trägt ein blaues Oberteil.",
            },
        ])

        # Slot that contains the first appearance → ERSTNENNUNG
        result = _build_persons_context(persons_df, 0.0, 10.0)
        assert "ERSTES SICHTBARES AUFTRETEN" in result

        # Slot that starts at the first appearance time → ERSTNENNUNG
        result = _build_persons_context(persons_df, 5.0, 10.0)
        assert "ERSTES SICHTBARES AUFTRETEN" in result

        # Slot that is entirely after the first appearance → FOLGEBENENNUNG
        result = _build_persons_context(persons_df, 15.0, 20.0)
        assert "WEITERES SICHTBARES AUFTRETEN" in result

    def test_old_embedded_person_prompts_are_removed_for_toggle_control(self):
        from backend.pipeline.gpt_description import _strip_legacy_person_prompt_sections

        system_prompt = (
            "AD-Regeln\n6. Personenbeschreibung – Erstnennung vs. Folgebenennung:\n"
            "    6.1 Nenne den Namen.\n7. Personen-Tracking über Szenen hinweg:\n"
            "    7.1 Nutze den Namen.\n7.3 Füge keine neuen visuellen Beschreibungen hinzu, wenn der Name bereits bekannt ist.\n"
            "Weitere Regel."
        )
        user_prompt = "Einleitung.\n---\nKONTEXT: PERSONEN IM SLOT (Erstnennung beachten!):\n{Personen}\n---\nEnde."

        cleaned_system, cleaned_user = _strip_legacy_person_prompt_sections(system_prompt, user_prompt)

        assert "Personenbeschreibung" not in cleaned_system
        assert "Weitere Regel." in cleaned_system
        assert "KONTEXT: PERSONEN IM SLOT" not in cleaned_user
        assert "Einleitung." in cleaned_user and "Ende." in cleaned_user

    def test_replaces_persisted_notebook_template_and_keeps_custom_tail(self):
        from backend.pipeline.gpt_description import _strip_legacy_person_prompt_sections

        legacy_prompt = """Hier ist deine Aufgabe für die Sprechpause von {Start} bis {Ende} ({Sprechpause:.2f}s).

---
REGELN FÜR AUDIODESKRIPTION:
{ADRegeln}
---
KONTEXT: SPRECHERTEXT (NICHT WIEDERHOLEN!):
{Transkript}
---
KONTEXT: GEDÄCHTNIS (NICHT WIEDERHOLEN!):
{Gedaechnis}
---
KONTEXT: PERSONEN IM SLOT (Erstnennung vs. Folgebenennung beachten!):
{Personen}
---
**FINALE ANWEISUNG UND LÄNGENLIMIT:**
{Silbenanzahl:.0f}
BESCHREIBUNG:

Bitte nenne auch die sichtbare Handlung."""

        _, cleaned_user = _strip_legacy_person_prompt_sections("", legacy_prompt)

        assert "{" not in cleaned_user
        assert "Bitte nenne auch die sichtbare Handlung." in cleaned_user
        assert cleaned_user.startswith("Beschreibe die neuen, für das Verständnis relevanten visuellen Informationen")
