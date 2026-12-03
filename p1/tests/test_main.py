"""Тесты игры Wordle. Запуск из папки p1: python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from main import (
    CORRECT,
    INCORRECT,
    MAX_ATTEMPTS,
    MISPLACED,
    WORDS,
    check_guess,
    choose_secret,
    format_result,
    normalize_guess,
    play,
    validate_guess,
)


def run_game(secret, answers):
    answers = iter(answers)
    output = []
    won = play(secret, read=lambda prompt: next(answers), write=output.append)
    return won, output


class NormalizeGuessTest(unittest.TestCase):
    def test_removes_spaces_and_lowers_case(self):
        self.assertEqual(normalize_guess("  КНИГА \n"), "книга")

    def test_replaces_yo_with_ye(self):
        self.assertEqual(normalize_guess("ЁЖИКИ"), "ежики")


class ValidateGuessTest(unittest.TestCase):
    def test_correct_word_passes(self):
        validate_guess("книга")

    def test_empty_input_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_guess("")

    def test_short_word_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "введено 3"):
            validate_guess("кот")

    def test_long_word_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "введено 6"):
            validate_guess("машина")

    def test_latin_letters_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "только русские буквы"):
            validate_guess("hello")

    def test_digits_and_spaces_are_rejected(self):
        for bad_input in ["12345", "кни1а", "кн га"]:
            with self.subTest(bad_input=bad_input):
                with self.assertRaises(ValueError):
                    validate_guess(bad_input)


class CheckGuessTest(unittest.TestCase):
    def test_exact_match(self):
        self.assertEqual(check_guess("книга", "книга"), [CORRECT] * 5)

    def test_no_common_letters(self):
        self.assertEqual(check_guess("книга", "дождь"), [INCORRECT] * 5)

    def test_letters_in_wrong_places(self):
        self.assertEqual(
            check_guess("сосна", "носок"),
            [MISPLACED, CORRECT, CORRECT, INCORRECT, INCORRECT],
        )

    def test_repeated_letter_is_marked_only_once(self):
        # в «книга» одна «а»
        self.assertEqual(
            check_guess("книга", "аааак"),
            [MISPLACED, INCORRECT, INCORRECT, INCORRECT, MISPLACED],
        )

    def test_correct_letter_is_not_counted_twice(self):
        self.assertEqual(check_guess("книга", "ааааа"), [INCORRECT] * 4 + [CORRECT])

    def test_different_lengths_are_rejected(self):
        with self.assertRaises(ValueError):
            check_guess("книга", "кот")


class FormatResultTest(unittest.TestCase):
    def test_all_statuses(self):
        marks = [CORRECT, MISPLACED, INCORRECT, INCORRECT, INCORRECT]
        self.assertEqual(format_result("книга", marks), "[К] (н)  и   г   а ")


class WordsTest(unittest.TestCase):
    def test_all_words_are_valid(self):
        for word in WORDS:
            with self.subTest(word=word):
                validate_guess(word)

    def test_no_duplicates(self):
        self.assertEqual(len(WORDS), len(set(WORDS)))


class ChooseSecretTest(unittest.TestCase):
    def test_same_seed_gives_same_word(self):
        self.assertEqual(choose_secret(WORDS, seed=42), choose_secret(WORDS, seed=42))

    def test_word_is_taken_from_list(self):
        self.assertIn(choose_secret(WORDS, seed=7), WORDS)


class PlayTest(unittest.TestCase):
    def test_win_on_first_attempt(self):
        won, output = run_game("книга", ["книга"])
        self.assertTrue(won)
        self.assertIn("Победа! Слово угадано с попытки 1.", output)

    def test_wrong_input_does_not_crash_or_spend_attempt(self):
        won, output = run_game("книга", ["hello", "кот", "", "книга"])
        self.assertTrue(won)
        self.assertEqual(sum(line.startswith("Ошибка:") for line in output), 3)
        self.assertIn("Победа! Слово угадано с попытки 1.", output)

    def test_loss_shows_secret_word(self):
        won, output = run_game("книга", ["дождь"] * MAX_ATTEMPTS)
        self.assertFalse(won)
        self.assertEqual(output[-1], "Попытки закончились. Загаданное слово: книга.")


if __name__ == "__main__":
    unittest.main()
