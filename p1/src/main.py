"""Игра Wordle на русском языке: нужно угадать существительное из 5 букв за 6 попыток."""
import argparse
import random

WORD_LENGTH = 5
MAX_ATTEMPTS = 6
RUSSIAN_LETTERS = set("абвгдежзийклмнопрстуфхцчшщъыьэюя")

CORRECT = "correct"      # на своем месте
MISPLACED = "misplaced"  # есть в слове, но в другом месте
INCORRECT = "incorrect"  # нет в слове

WORDS = [
    "банан", "багаж", "балет", "басня", "бетон", "билет", "бочка", "буква", "булка", "ведро",
    "вилка", "вишня", "волна", "время", "герой", "глина", "голос", "город", "гроза", "груша",
    "дождь", "доска", "дрова", "жираф", "завод", "замок", "запах", "зебра", "земля", "зерно",
    "игрок", "искра", "карта", "кефир", "кисть", "класс", "клоун", "книга", "кобра", "комар",
    "кость", "кошка", "кровь", "крыша", "кукла", "лампа", "лапша", "лента", "лимон", "лодка",
    "ложка", "марка", "маска", "масло", "мачта", "метро", "мешок", "мираж", "мороз", "мотор",
    "мусор", "набор", "народ", "нитка", "норка", "носок", "огонь", "океан", "олень", "опера",
    "осень", "отдых", "отряд", "палка", "папка", "парус", "пенал", "песок", "печка", "пилот",
    "пирог", "плита", "повар", "поезд", "полка", "порог", "почта", "птица", "пульт", "пушка",
    "радио", "рамка", "ручка", "рынок", "салат", "сапог", "сахар", "свеча", "север", "семья",
    "сетка", "скала", "слива", "слово", "сокол", "сосна", "спина", "спорт", "стена", "сумка",
    "тайга", "танец", "театр", "тесто", "товар", "трава", "тропа", "труба", "туман", "уголь",
    "удача", "улица", "успех", "факел", "фильм", "фрукт", "халат", "хвост", "холод", "центр",
    "чайка", "честь", "число", "шапка", "шарик", "школа", "шутка", "щенок", "экран", "ягода",
    "якорь",
]


def normalize_guess(text):
    return text.strip().lower().replace("ё", "е")


def validate_guess(guess):
    if not guess:
        raise ValueError(f"введите слово из {WORD_LENGTH} букв")
    if not all(letter in RUSSIAN_LETTERS for letter in guess):
        raise ValueError("используйте только русские буквы, без цифр, пробелов и знаков")
    if len(guess) != WORD_LENGTH:
        raise ValueError(f"нужно ровно {WORD_LENGTH} букв, а введено {len(guess)}")


def check_guess(secret, guess):
    if len(secret) != len(guess):
        raise ValueError("загаданное слово и догадка должны быть одной длины")

    marks = [INCORRECT] * len(guess)
    remaining = {}  # буква загаданного слова -> сколько раз еще не найдена

    # Два прохода, чтобы повторяющаяся буква не подсвечивалась больше раз, чем она есть в слове.
    for index in range(len(guess)):
        if guess[index] == secret[index]:
            marks[index] = CORRECT
        else:
            letter = secret[index]
            remaining[letter] = remaining.get(letter, 0) + 1

    for index in range(len(guess)):
        letter = guess[index]
        if marks[index] != CORRECT and remaining.get(letter, 0) > 0:
            marks[index] = MISPLACED
            remaining[letter] -= 1

    return marks


def format_result(guess, marks):
    cells = []
    for letter, mark in zip(guess, marks):
        if mark == CORRECT:
            cells.append(f"[{letter.upper()}]")
        elif mark == MISPLACED:
            cells.append(f"({letter})")
        else:
            cells.append(f" {letter} ")
    return "".join(cells)   # Убрал пробел для появления ошибки


def choose_secret(words, seed=None):
    return random.Random(seed).choice(words)


# read и write передаются параметрами, чтобы тесты могли подменить ввод и вывод.
def play(secret, read=input, write=print, max_attempts=MAX_ATTEMPTS):
    write(f"Угадайте существительное из {WORD_LENGTH} букв за {max_attempts} попыток.")
    write("Обозначения: [К] – буква на месте, (н) – есть в слове, но не здесь, и – нет в слове.")

    attempt = 1
    while attempt <= max_attempts:
        guess = normalize_guess(read(f"Попытка {attempt}/{max_attempts}: "))
        try:
            validate_guess(guess)
        except ValueError as error:
            write(f"Ошибка: {error}. Попытка не потрачена.")
            continue

        write(format_result(guess, check_guess(secret, guess)))
        if guess == secret:
            write(f"Победа! Слово угадано с попытки {attempt}.")
            return True
        attempt += 1

    write(f"Попытки закончились. Загаданное слово: {secret}.")
    return False


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Wordle на русском: угадайте слово из 5 букв за 6 попыток.")
    parser.add_argument(
        "--seed",
        type=int,
        help="целое число; с одним и тем же seed загадывается одно и то же слово",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    secret = choose_secret(WORDS, args.seed)
    try:
        play(secret)
    except (KeyboardInterrupt, EOFError):
        print("\nИгра прервана.")


if __name__ == "__main__":
    main()
