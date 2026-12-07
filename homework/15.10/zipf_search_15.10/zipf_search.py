import math
import random
import sys


def linear_search(items: list[str], target: str) -> int:
    """Perform linear scan and return the number of comparisons until target is found."""
    comparisons = 0
    for item in items:
        comparisons += 1
        if item == target:
            return comparisons
    return comparisons


def main() -> None:
    random.seed(42)
    n = 20
    num_queries = 1000

    # 1. Формируем список из n=20 строковых ключей и рассчитываем вероятности по закону Ципфа
    keys = [f"key_{i:02d}" for i in range(1, n + 1)]
    inv_ranks = [1.0 / l for l in range(1, n + 1)]
    harmonic_n = sum(inv_ranks)
    c = 1.0 / harmonic_n
    probs = [c / l for l in range(1, n + 1)]

    print(f"n = {n}")
    print(f"H_n = sum(1/i) = {harmonic_n:.6f}")
    print(f"Нормировочная константа c = {c:.6f}\n")

    print(f"{'Позиция l':>10} | {'Ключ':<8} | {'1/l':>10} | {'Вероятность p(l)':>18}")
    print("-" * 55)
    for l, key, inv_l, p in zip(range(1, n + 1), keys, inv_ranks, probs):
        print(f"{l:>10} | {key:<8} | {inv_l:>10.6f} | {p:>18.6f}")
    print("-" * 55)
    print(f"Сумма вероятностей sum(p(l)) = {sum(probs):.10f}\n")

    # 2. Последовательный поиск в упорядоченном по частоте списке (1000 запросов)
    queries_ordered = random.choices(keys, weights=probs, k=num_queries)
    steps_ordered = [linear_search(keys, q) for q in queries_ordered]
    avg_ordered = sum(steps_ordered) / num_queries

    # 3. Последовательный поиск в случайно перемешанном списке (1000 запросов)
    shuffled_keys = keys.copy()
    random.shuffle(shuffled_keys)
    queries_shuffled = random.choices(keys, weights=probs, k=num_queries)
    steps_shuffled = [linear_search(shuffled_keys, q) for q in queries_shuffled]
    avg_shuffled = sum(steps_shuffled) / num_queries

    speedup = avg_shuffled / avg_ordered
    reduction_pct = (1.0 - avg_ordered / avg_shuffled) * 100.0

    print("=== Результаты экспериментов (1000 запросов) ===")
    print(f"Среднее число шагов (упорядоченный список):  {avg_ordered:.4f}")
    print(f"Среднее число шагов (случайный список):      {avg_shuffled:.4f}")
    print(f"Ускорение: в {speedup:.2f} раза (уменьшение на {reduction_pct:.2f}%)\n")

    # 4. Сопоставление с теоретическими оценками
    t_theor = sum(p * l for l, p in enumerate(probs, start=1))
    t_theor_random = (n + 1) / 2.0
    ln_n = math.log(n)
    k_theor = t_theor / ln_n
    k_exp = avg_ordered / ln_n

    print("=== Теоретические оценки ===")
    print(f"Точное теоретическое среднее (упорядоченный): t_теор = {t_theor:.4f}")
    print(f"Теоретическое среднее (случайный порядок):    (n+1)/2 = {t_theor_random:.4f}")
    print(f"Отклонение эксперимента от теории: {abs(avg_ordered - t_theor):.4f} "
          f"({abs(avg_ordered - t_theor) / t_theor * 100:.2f}%)")
    print(f"ln({n}) = {ln_n:.4f}")
    print(f"Константа k = t_теор / ln(n) = {k_theor:.4f}")
    print(f"Константа k_эксп = t_эксп / ln(n) = {k_exp:.4f}")

    if sys.stdin and sys.stdin.isatty():
        try:
            input("\nНажмите Enter для выхода...")
        except EOFError:
            pass


if __name__ == "__main__":
    main()
