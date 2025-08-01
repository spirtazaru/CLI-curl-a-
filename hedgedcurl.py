import argparse
import asyncio
import aiohttp
import sys

TIMEOUT_EXIT_CODE = 228

async def fetch(session, url):
    try:
        async with session.get(url) as response:
            text = await response.text()
            return url, response.status, dict(response.headers), text, None
    except asyncio.TimeoutError:
        return url, None, None, None, "Таймаут запроса"
    except Exception as e:
        return url, None, None, None, str(e)


async def main():
    parser = argparse.ArgumentParser(
        description="hedgedcurl — утилита для хеджированных HTTP-запросов"
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        default=15,
        help="Таймаут для всех HTTP запросов (в секундах), по умолчанию 15",
    )
    parser.add_argument("urls", nargs="+", help="Список URL для запроса")
    args = parser.parse_args()

    print(f"Таймаут: {args.timeout} секунд")
    print("URL-адреса:", args.urls)

    timeout = aiohttp.ClientTimeout(total=args.timeout)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        tasks = [asyncio.create_task(fetch(session, url)) for url in args.urls]

        try:
            done, pending = await asyncio.wait(
                tasks, return_when=asyncio.FIRST_COMPLETED, timeout=args.timeout
            )

            if not done:
                print(f"\nВсе запросы превысили таймаут {args.timeout} сек.")
                sys.exit(TIMEOUT_EXIT_CODE)

            # Берём первый завершённый результат
            url, status, headers, text, error = done.pop().result()

            print(f"\nПервым ответил: {url}")
            if error:
                print(f"Ошибка: {error}")
            else:
                print(f"Статус: {status}")
                print("Заголовки:")
                for k, v in headers.items():
                    print(f"  {k}: {v}")
                print("Тело ответа:")
                print(text[:500] + ("\n... (обрезано)" if len(text) > 500 else ""))

        finally:
            for task in pending:
                task.cancel()


if __name__ == "__main__":
    asyncio.run(main())
