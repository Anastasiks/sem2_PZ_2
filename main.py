import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("program.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

matrix = [
    [6, 12, 20, 24],
    [9, 7, 9, 28],
    [23, 18, 15, 19],
    [27, 24, 21, 15]
]

strategies = ["A1", "A2", "A3", "A4"]
states = ["P1", "P2", "P3", "P4"]

p = 0.5

def print_matrix(title, data, row_names=None, col_names=None):
    print(f"\n{title}")
    if col_names:
        print("     " + "  ".join(f"{name:>5}" for name in col_names))
    for i, row in enumerate(data):
        prefix = f"{row_names[i]:>3} " if row_names else ""
        print(prefix + " ".join(f"{value:>6}" for value in row))


def get_column_mins(data):
    col_mins = []
    cols = len(data[0])
    for j in range(cols):
        min_value = min(data[i][j] for i in range(len(data)))
        col_mins.append(min_value)
    return col_mins


def build_risk_matrix(cost_matrix):
    logger.info("Строим матрицу рисков")
    col_mins = get_column_mins(cost_matrix)
    logger.info(f"Минимумы по столбцам: {col_mins}")

    risk_matrix = []
    for row in cost_matrix:
        risk_row = []
        for j in range(len(row)):
            risk = row[j] - col_mins[j]
            risk_row.append(risk)
        risk_matrix.append(risk_row)

    logger.info(f"Матрица рисков построена: {risk_matrix}")
    return risk_matrix, col_mins


def wald_criterion(cost_matrix):
    logger.info("Считаем критерий Вальда")
    row_max = [max(row) for row in cost_matrix]
    best_value = min(row_max)
    best_index = row_max.index(best_value)

    logger.info(f"Максимумы по строкам: {row_max}")
    logger.info(f"Лучшее значение по Вальду: {best_value}, стратегия: {strategies[best_index]}")

    return row_max, best_index, best_value


def savage_criterion(risk_matrix):
    logger.info("Считаем критерий Сэвиджа")
    row_max = [max(row) for row in risk_matrix]
    best_value = min(row_max)
    best_index = row_max.index(best_value)

    logger.info(f"Максимальные риски по строкам: {row_max}")
    logger.info(f"Лучшее значение по Сэвиджу: {best_value}, стратегия: {strategies[best_index]}")

    return row_max, best_index, best_value


def hurwicz_criterion_for_risk(risk_matrix, alpha=0.5):
    logger.info("Считаем критерий Гурвица по матрице рисков")

    values = []
    details = []

    for row in risk_matrix:
        row_min = min(row)
        row_max = max(row)
        h = alpha * row_max + (1 - alpha) * row_min
        values.append(h)
        details.append((row_min, row_max, h))

    best_value = min(values)
    best_index = values.index(best_value)

    logger.info(f"Расчёты по Гурвицу: {details}")
    logger.info(f"Лучшее значение по Гурвицу: {best_value}, стратегия: {strategies[best_index]}")

    return details, best_index, best_value


def main():
    logger.info("Программа запущена")

    print_matrix("Исходная матрица затрат:", matrix, strategies, states)

    # Критерий Вальда
    wald_values, wald_index, wald_best = wald_criterion(matrix)

    # Матрица рисков
    risk_matrix, col_mins = build_risk_matrix(matrix)
    print_matrix("Матрица рисков:", risk_matrix, strategies, states)

    # Критерий Сэвиджа
    savage_values, savage_index, savage_best = savage_criterion(risk_matrix)

    # Критерий Гурвица
    hurwicz_details, hurwicz_index, hurwicz_best = hurwicz_criterion_for_risk(risk_matrix, p)

    # Вывод в консоль
    print("\nРЕЗУЛЬТАТЫ")
    print("Критерий Вальда:")
    for i, value in enumerate(wald_values):
        print(f"  {strategies[i]}: max = {value}")
    print(f"  Лучшая стратегия: {strategies[wald_index]}")

    print("\nКритерий Сэвиджа:")
    for i, value in enumerate(savage_values):
        print(f"  {strategies[i]}: max риск = {value}")
    print(f"  Лучшая стратегия: {strategies[savage_index]}")

    print("\nКритерий Гурвица:")
    for i, (row_min, row_max, h) in enumerate(hurwicz_details):
        print(f"  {strategies[i]}: min = {row_min}, max = {row_max}, H = {h}")
    print(f"  Лучшая стратегия: {strategies[hurwicz_index]}")

    report_text = f"""
ОТЧЁТ ПО ВЫПОЛНЕНИЮ ЗАДАЧИ

1. Исходные данные

Рассматривается задача выбора оптимальной стратегии транспортного предприятия.
Исходная матрица затрат:

        P1   P2   P3   P4
A1      6   12   20   24
A2      9    7    9   28
A3     23   18   15   19
A4     27   24   21   15

2. Критерий Вальда

Для каждой стратегии находим максимальные затраты:
A1 -> 24
A2 -> 28
A3 -> 23
A4 -> 27

Выбираем минимальное из этих значений:
min(24, 28, 23, 27) = 23

Оптимальная стратегия по критерию Вальда: {strategies[wald_index]}

3. Построение матрицы рисков

Минимальные значения по столбцам:
P1 -> {col_mins[0]}
P2 -> {col_mins[1]}
P3 -> {col_mins[2]}
P4 -> {col_mins[3]}

Матрица рисков:

        P1   P2   P3   P4
A1      0    5   11    9
A2      3    0    0   13
A3     17   11    6    4
A4     21   17   12    0

4. Критерий Сэвиджа

Для каждой стратегии находим максимальный риск:
A1 -> 11
A2 -> 13
A3 -> 17
A4 -> 21

Выбираем минимальное значение:
min(11, 13, 17, 21) = 11

Оптимальная стратегия по критерию Сэвиджа: {strategies[savage_index]}

5. Критерий Гурвица

Используем коэффициент p = {p}

Формула:
H = p * max(rij) + (1 - p) * min(rij)

A1 -> H = {hurwicz_details[0][2]}
A2 -> H = {hurwicz_details[1][2]}
A3 -> H = {hurwicz_details[2][2]}
A4 -> H = {hurwicz_details[3][2]}

Выбираем минимальное значение:
Оптимальная стратегия по критерию Гурвица: {strategies[hurwicz_index]}

6. Итоговый вывод

По критерию Вальда выбрана стратегия {strategies[wald_index]}.
По критерию Сэвиджа выбрана стратегия {strategies[savage_index]}.
По критерию Гурвица выбрана стратегия {strategies[hurwicz_index]}.

Лог работы программы сохранён в файле program.log.
"""

    with open("report.txt", "w", encoding="utf-8") as file:
        file.write(report_text.strip())

    logger.info("Отчёт сохранён в файл report.txt")
    logger.info("Программа завершена")


if __name__ == "__main__":
    main()