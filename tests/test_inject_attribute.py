"""Attribute injected errors: one colour, count, side or posture word changed (gapcaster.inject.attribute)."""
from gapcaster.inject import attribute


def test_each_kind_changes_exactly_one_word():
    assert attribute("Celia opens a red door.", 0, set()) == ("colour", "Celia opens a blue door.")
    assert attribute("Two guards wait by the gate.", 1, set()) == ("count", "Three guards wait by the gate.")
    assert attribute("He turns left at the bridge.", 2, set()) == ("side", "He turns right at the bridge.")
    assert attribute("Thom sits at a desk.", 3, set()) == ("posture", "Thom stands at a desk.")


def test_the_new_word_is_never_one_the_facts_support():
    kind, line = attribute("Celia opens a red door.", 0, {"blue", "green"})
    assert kind == "colour" and "blue" not in line and "green" not in line and "red" not in line
    assert attribute("He turns left.", 2, {"right"}) is None


def test_lines_without_such_words_get_none_and_the_rotation_is_fixed():
    assert attribute("A robot raises its arm.", 0, set()) is None
    line = "Two people sit on the left by a red car."
    assert [attribute(line, i, set())[0] for i in range(4)] == ["colour", "count", "side", "posture"]
