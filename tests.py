import subprocess
import sys


def run_test(description, args):
    print(f"\n=== {description} ===")
    try:
        # Запускаем скрипт hedgedcurl.py с аргументами
        result = subprocess.run(
            [sys.executable, "hedgedcurl.py"] + args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=20,
        )

        # Вывод программы
        print(result.stdout)

        # Если возврат != 0, считаем тест не пройденным
        if result.returncode != 0 and result.returncode != 228:
            print(
                f"❌ Тест '{description}' провален! Код возврата: {result.returncode}"
            )
        else:
            print(f"✅ Тест '{description}' пройден.")

    except subprocess.TimeoutExpired:
        print(f"❌ Тест '{description}' превысил время выполнения!")


if __name__ == "__main__":
    # Тест 1: быстрый и медленный URL
    run_test(
        "Быстрый и медленный URL",
        ["-t", "5", "https://httpbin.org/delay/1", "https://httpbin.org/delay/10"],
    )

    # Тест 2: оба URL быстрые
    run_test(
        "Оба URL быстрые", ["-t", "5", "https://httpbin.org/get", "https://example.com"]
    )

    # Тест 3: несуществующий домен
    run_test(
        "Неверный URL",
        ["-t", "5", "https://nonexistent.example.com", "https://httpbin.org/get"],
    )
