from enum import Enum, auto
from pathlib import Path
import random
import sys


class CellState(Enum):
    EMPTY = auto()
    OCCUPIED = auto()
    DELETED = auto()


class HashEntry:
    __slots__ = ("key", "value", "state")

    def __init__(self):
        self.key = None
        self.value = None
        self.state = CellState.EMPTY


class LinearProbingHashTable:
    def __init__(self, capacity: int, step: int = 1):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.step = step
        self.table = [HashEntry() for _ in range(capacity)]
        self.size = 0

    @property
    def load_factor(self) -> float:
        return self.size / self.capacity if self.capacity > 0 else 0.0

    def _addr(self, key: int, attempt: int) -> int:
        h = key % self.capacity
        return (h + self.step * attempt) % self.capacity

    def insert(self, key: int, value: any) -> bool:
        if self.size >= self.capacity:
            return False
        i = 0
        while i < self.capacity:
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY or cell.state == CellState.DELETED:
                cell.key = key
                cell.value = value
                cell.state = CellState.OCCUPIED
                self.size += 1
                return True
            if cell.state == CellState.OCCUPIED and cell.key == key:
                cell.value = value
                return True
            i += 1
        return False

    def search(self, key: int) -> any:
        i = 0
        probes = 0
        while i < self.capacity:
            probes += 1
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY:
                return None
            if cell.state == CellState.OCCUPIED and cell.key == key:
                return cell.value
            i += 1
        return None

    def delete(self, key: int) -> bool:
        i = 0
        while i < self.capacity:
            addr = self._addr(key, i)
            cell = self.table[addr]
            if cell.state == CellState.EMPTY:
                return False
            if cell.state == CellState.OCCUPIED and cell.key == key:
                cell.state = CellState.DELETED
                self.size -= 1
                return True
            i += 1
        return False

    def stats_probes(self, keys: list[int]) -> float:
        total_probes = 0
        for k in keys:
            i = 0
            probes = 0
            while i < self.capacity:
                probes += 1
                addr = self._addr(k, i)
                cell = self.table[addr]
                if cell.state == CellState.EMPTY:
                    break
                if cell.state == CellState.OCCUPIED and cell.key == k:
                    break
                i += 1
            total_probes += probes
        return total_probes / len(keys) if keys else 0.0

    def distribution(self) -> list[int]:
        hits = [0] * self.capacity
        keys = [cell.key for cell in self.table if cell.state == CellState.OCCUPIED]
        for k in keys:
            i = 0
            while i < self.capacity:
                addr = self._addr(k, i)
                hits[addr] += 1
                cell = self.table[addr]
                if cell.state == CellState.EMPTY:
                    break
                if cell.state == CellState.OCCUPIED and cell.key == k:
                    break
                i += 1
        return hits


def compute_distribution_stats(hits: list[int], capacity: int) -> dict[str, float]:
    min_hits = min(hits)
    max_hits = max(hits)
    avg_hits = sum(hits) / capacity
    variance = sum((x - avg_hits) ** 2 for x in hits) / capacity
    return {
        "min_hits": min_hits,
        "max_hits": max_hits,
        "avg_hits": avg_hits,
        "variance": variance,
    }


def run_series(capacity: int, max_keys: int, seed: int = 42):
    ht = LinearProbingHashTable(capacity, step=1)
    keys_inserted = []
    results = []  # (n_keys, load_factor, avg_probes)

    rng = random.Random(seed)
    for n_keys in range(5, max_keys + 1, 5):
        for _ in range(5):
            k = rng.randint(0, 10_000)
            ht.insert(k, f"val_{k}")
            keys_inserted.append(k)
        lf = ht.load_factor
        avg_p = ht.stats_probes(keys_inserted)
        results.append((n_keys, lf, avg_p))

    return ht, keys_inserted, results


def save_svg_line_chart(
    series_list: list[tuple[str, str, list[tuple[float, float]]]],
    title: str,
    x_label: str,
    y_label: str,
    out_path: Path,
) -> None:
    """Save a clean standalone SVG line chart without external dependencies."""
    w, h = 800, 480
    ml, mr, mt, mb = 70, 30, 50, 60
    pw, ph = w - ml - mr, h - mt - mb

    all_x = [x for _, _, pts in series_list for x, _ in pts]
    all_y = [y for _, _, pts in series_list for _, y in pts]
    x_min, x_max = 0.0, max(1.0, max(all_x))
    y_min, y_max = 0.8, max(all_y) * 1.12

    def sx(x: float) -> float:
        return ml + (x - x_min) / (x_max - x_min) * pw

    def sy(y: float) -> float:
        return mt + ph - (y - y_min) / (y_max - y_min) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'style="background:#ffffff;font-family:Segoe UI,Arial,sans-serif;">',
        f'<text x="{w/2:.1f}" y="28" text-anchor="middle" font-size="16" font-weight="bold" fill="#222">{title}</text>',
    ]

    # Grid & axes ticks
    for i in range(6):
        xv = x_min + (x_max - x_min) * i / 5
        xp = sx(xv)
        lines.append(f'<line x1="{xp:.1f}" y1="{mt}" x2="{xp:.1f}" y2="{mt+ph}" stroke="#e5e7eb" stroke-width="1"/>')
        lines.append(f'<text x="{xp:.1f}" y="{mt+ph+20}" text-anchor="middle" font-size="12" fill="#555">{xv:.2f}</text>')

        yv = y_min + (y_max - y_min) * i / 5
        yp = sy(yv)
        lines.append(f'<line x1="{ml}" y1="{yp:.1f}" x2="{ml+pw}" y2="{yp:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
        lines.append(f'<text x="{ml-10}" y="{yp+4:.1f}" text-anchor="end" font-size="12" fill="#555">{yv:.2f}</text>')

    # Axes
    lines.append(f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt+ph}" stroke="#333" stroke-width="1.5"/>')
    lines.append(f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" stroke="#333" stroke-width="1.5"/>')
    lines.append(f'<text x="{ml+pw/2:.1f}" y="{h-15}" text-anchor="middle" font-size="13" fill="#222">{x_label}</text>')
    lines.append(
        f'<text x="20" y="{mt+ph/2:.1f}" text-anchor="middle" font-size="13" fill="#222" '
        f'transform="rotate(-90 20 {mt+ph/2:.1f})">{y_label}</text>'
    )

    # Data series
    for idx, (label, color, pts) in enumerate(series_list):
        poly = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in pts)
        lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.5" points="{poly}"/>')
        for x, y in pts:
            lines.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4" fill="{color}"/>')
        ly = mt + 16 + idx * 22
        lx = ml + 20
        lines.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+22}" y2="{ly}" stroke="{color}" stroke-width="2.5"/>')
        lines.append(f'<text x="{lx+28}" y="{ly+4}" font-size="12" fill="#222">{label}</text>')

    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def save_plots(results_97, results_128, out_dir: Path) -> str:
    pts_97 = [(r[1], r[2]) for r in results_97]
    pts_128 = [(r[1], r[2]) for r in results_128]

    try:
        import matplotlib.pyplot as plt
    except ImportError:
        save_svg_line_chart(
            [("capacity = 97", "#1f77b4", pts_97)],
            "Зависимость среднего числа проб от load_factor (capacity = 97)",
            "load_factor",
            "Среднее число проб (avg_probes)",
            out_dir / "avg_probes_vs_load_factor.svg",
        )
        save_svg_line_chart(
            [
                ("capacity = 97 (простое)", "#1f77b4", pts_97),
                ("capacity = 128 (степень двойки)", "#d62728", pts_128),
            ],
            "Сравнение среднего числа проб: capacity = 97 vs 128",
            "load_factor",
            "Среднее число проб (avg_probes)",
            out_dir / "size_comparison.svg",
        )
        return "SVG"

    # График 1: Зависимость среднего числа проб от load_factor (capacity = 97)
    xs = [r[1] for r in results_97]
    ys = [r[2] for r in results_97]

    plt.figure(figsize=(8, 5))
    plt.plot(xs, ys, marker="o", linewidth=2, color="#1f77b4", label="capacity = 97")
    plt.axvline(0.7, color="orange", linestyle="--", linewidth=1.2, label="load_factor = 0.7")
    plt.axvline(0.8, color="red", linestyle="--", linewidth=1.2, label="load_factor = 0.8")
    plt.title("Зависимость среднего числа проб от коэффициента заполнения (capacity = 97)")
    plt.xlabel("load_factor")
    plt.ylabel("Среднее число проб (avg_probes)")
    plt.grid(True, linestyle=":", alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "avg_probes_vs_load_factor.png", dpi=150)
    plt.close()

    # График 2: Сравнение capacity = 97 (простое) и capacity = 128 (степень двойки)
    xs_128 = [r[1] for r in results_128]
    ys_128 = [r[2] for r in results_128]

    plt.figure(figsize=(8, 5))
    plt.plot(xs, ys, marker="o", linewidth=2, label="capacity = 97 (простое)")
    plt.plot(xs_128, ys_128, marker="s", linewidth=2, label="capacity = 128 (степень двойки)")
    plt.title("Сравнение среднего числа проб: capacity = 97 vs 128")
    plt.xlabel("load_factor")
    plt.ylabel("Среднее число проб (avg_probes)")
    plt.grid(True, linestyle=":", alpha=0.7)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "size_comparison.png", dpi=150)
    plt.close()
    return "PNG"


def main() -> None:
    out_dir = Path(__file__).resolve().parent

    # Эксперимент 1: capacity = 97, партии по 5 ключей от 5 до 85
    ht_97, _, results_97 = run_series(capacity=97, max_keys=85, seed=42)

    print("=== Эксперимент 1: Зависимость среднего числа проб от load_factor (capacity = 97) ===")
    print(f"{'Число ключей':>12} | {'load_factor':>11} | {'Среднее число проб':>18}")
    print("-" * 48)
    for n_keys, lf, avg_p in results_97:
        print(f"{n_keys:>12} | {lf:>11.4f} | {avg_p:>18.4f}")

    # Эксперимент 2: Равномерность распределения нагрузки (85 ключей, capacity = 97)
    hits_97 = ht_97.distribution()
    stats_97 = compute_distribution_stats(hits_97, ht_97.capacity)
    print("\n=== Эксперимент 2: Равномерность распределения (capacity = 97, 85 ключей) ===")
    print(f"min_hits = {stats_97['min_hits']}")
    print(f"max_hits = {stats_97['max_hits']}")
    print(f"avg_hits = {stats_97['avg_hits']:.4f}")
    print(f"variance = {stats_97['variance']:.4f}")

    # Эксперимент 3: Влияние размера таблицы (97 vs 128)
    ht_128, _, results_128 = run_series(capacity=128, max_keys=110, seed=42)
    hits_128 = ht_128.distribution()
    stats_128 = compute_distribution_stats(hits_128, ht_128.capacity)

    print("\n=== Эксперимент 3: Влияние размера таблицы (97 vs 128) ===")
    print(
        f"capacity =  97 | size = {ht_97.size:>3} | load_factor = {ht_97.load_factor:.4f} | "
        f"avg_probes = {results_97[-1][2]:.4f} | min = {stats_97['min_hits']} | "
        f"max = {stats_97['max_hits']} | avg_hits = {stats_97['avg_hits']:.4f} | "
        f"variance = {stats_97['variance']:.4f}"
    )
    print(
        f"capacity = 128 | size = {ht_128.size:>3} | load_factor = {ht_128.load_factor:.4f} | "
        f"avg_probes = {results_128[-1][2]:.4f} | min = {stats_128['min_hits']} | "
        f"max = {stats_128['max_hits']} | avg_hits = {stats_128['avg_hits']:.4f} | "
        f"variance = {stats_128['variance']:.4f}"
    )

    plot_fmt = save_plots(results_97, results_128, out_dir)
    print(f"\nГрафики ({plot_fmt}) сохранены в папку: {out_dir}")

    if sys.stdin and sys.stdin.isatty():
        try:
            input("\nНажмите Enter для выхода...")
        except EOFError:
            pass


if __name__ == "__main__":
    main()
