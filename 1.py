import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QSpinBox, QComboBox, QPushButton,
                             QLineEdit, QGroupBox, QTableWidget, QTableWidgetItem)
from PyQt5.QtCore import Qt
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import numpy as np


class SalaryCalculator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Расчет расходной части заработной платы")
        self.setGeometry(100, 100, 800, 700)

        # Константы
        self.MROT = 15279
        self.SALARY = 28000
        self.NDFL_PERCENT = 13
        self.UNION_PERCENT = 1

        # Данные для тарифной сетки
        self.tariff_data = {
            "1": 1.00,
            "2": 1.30,
            "3": 1.55,
            "4": 1.85
        }

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Верхняя часть с вводом данных
        input_group = QGroupBox("Вводимые данные")
        input_layout = QVBoxLayout()

        # Количество иждивенцев
        dependents_layout = QHBoxLayout()
        dependents_layout.addWidget(QLabel("Количество иждивенцев:"))
        self.dependents_spin = QSpinBox()
        self.dependents_spin.setRange(1, 10)
        self.dependents_spin.setValue(1)
        dependents_layout.addWidget(self.dependents_spin)
        dependents_layout.addStretch()
        input_layout.addLayout(dependents_layout)

        # Вычеты
        deductions_layout = QHBoxLayout()
        deductions_layout.addWidget(QLabel("Вычет на работника, руб.:"))
        self.worker_deduction = QLineEdit("500")
        self.worker_deduction.setReadOnly(False)
        deductions_layout.addWidget(self.worker_deduction)

        deductions_layout.addWidget(QLabel("Вычет на 1 иждивенца, руб.:"))
        self.dependent_deduction = QLineEdit("1200")
        self.dependent_deduction.setReadOnly(False)
        deductions_layout.addWidget(self.dependent_deduction)
        input_layout.addLayout(deductions_layout)

        # Членство в профсоюзе
        union_layout = QHBoxLayout()
        union_layout.addWidget(QLabel("Членство в профсоюзе:"))
        self.union_combo = QComboBox()
        self.union_combo.addItems(["да", "нет"])
        union_layout.addWidget(self.union_combo)
        union_layout.addStretch()
        input_layout.addLayout(union_layout)

        input_group.setLayout(input_layout)
        main_layout.addWidget(input_group)

        # Средняя часть с кнопками расчета
        calc_group = QGroupBox("Расчеты")
        calc_layout = QVBoxLayout()

        # Кнопка НДФЛ
        ndfl_layout = QHBoxLayout()
        self.ndfl_btn = QPushButton("НДФЛ")
        self.ndfl_btn.clicked.connect(self.calculate_ndfl)
        ndfl_layout.addWidget(self.ndfl_btn)

        self.ndfl_result = QLineEdit()
        self.ndfl_result.setReadOnly(True)
        self.ndfl_result.setPlaceholderText("Результат расчета НДФЛ")
        ndfl_layout.addWidget(self.ndfl_result)
        calc_layout.addLayout(ndfl_layout)

        # Кнопка профсоюзного взноса
        union_fee_layout = QHBoxLayout()
        self.union_fee_btn = QPushButton("Профсоюзный взнос")
        self.union_fee_btn.clicked.connect(self.calculate_union_fee)
        union_fee_layout.addWidget(self.union_fee_btn)

        self.union_fee_result = QLineEdit()
        self.union_fee_result.setReadOnly(True)
        self.union_fee_result.setPlaceholderText("Результат расчета профвзноса")
        union_fee_layout.addWidget(self.union_fee_result)
        calc_layout.addLayout(union_fee_layout)

        # Кнопка итого удержано
        total_layout = QHBoxLayout()
        self.total_btn = QPushButton("Итого удержано")
        self.total_btn.clicked.connect(self.calculate_total)
        total_layout.addWidget(self.total_btn)

        self.total_result = QLineEdit()
        self.total_result.setReadOnly(True)
        self.total_result.setPlaceholderText("Сумма всех удержаний")
        total_layout.addWidget(self.total_result)
        calc_layout.addLayout(total_layout)

        calc_group.setLayout(calc_layout)
        main_layout.addWidget(calc_group)

        # Тарифная сетка
        tariff_group = QGroupBox("Тарифная сетка")
        tariff_layout = QVBoxLayout()

        self.tariff_table = QTableWidget()
        self.tariff_table.setRowCount(4)
        self.tariff_table.setColumnCount(2)
        self.tariff_table.setHorizontalHeaderLabels(["Тарифный разряд", "Тарифный коэффициент"])
        self.tariff_table.verticalHeader().setVisible(False)

        # Заполняем таблицу
        for i, (grade, coeff) in enumerate(self.tariff_data.items()):
            self.tariff_table.setItem(i, 0, QTableWidgetItem(grade))
            self.tariff_table.setItem(i, 1, QTableWidgetItem(str(coeff)))

        tariff_layout.addWidget(self.tariff_table)

        # МРОТ
        mrot_layout = QHBoxLayout()
        mrot_layout.addWidget(QLabel("МРОТ (минимальный размер оплаты труда):"))
        self.mrot_label = QLineEdit(str(self.MROT))
        self.mrot_label.setReadOnly(True)
        mrot_layout.addWidget(self.mrot_label)
        tariff_layout.addLayout(mrot_layout)

        tariff_group.setLayout(tariff_layout)
        main_layout.addWidget(tariff_group)

        # Кнопка гистограммы
        self.histogram_btn = QPushButton("Гистограмма занятости")
        self.histogram_btn.clicked.connect(self.show_histogram)
        main_layout.addWidget(self.histogram_btn)

        # Область для гистограммы
        self.figure = plt.figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas)

    def calculate_ndfl(self):
        try:
            salary = self.SALARY
            worker_deduction = float(self.worker_deduction.text())
            dependent_deduction = float(self.dependent_deduction.text())
            dependents = self.dependents_spin.value()

            ndfl = (salary - worker_deduction - dependents * dependent_deduction) * self.NDFL_PERCENT / 100

            if ndfl < 0:
                ndfl = 0

            self.ndfl_result.setText(f"{ndfl:.2f}")

        except Exception as e:
            self.ndfl_result.setText("Ошибка расчета")

    def calculate_union_fee(self):
        try:
            if self.union_combo.currentText() == "да":
                union_fee = self.SALARY * self.UNION_PERCENT / 100
            else:
                union_fee = 0

            self.union_fee_result.setText(f"{union_fee:.2f}")

        except Exception as e:
            self.union_fee_result.setText("Ошибка расчета")

    def calculate_total(self):
        try:
            ndfl = float(self.ndfl_result.text()) if self.ndfl_result.text() else 0
            union_fee = float(self.union_fee_result.text()) if self.union_fee_result.text() else 0

            total = ndfl + union_fee
            self.total_result.setText(f"{total:.2f}")

        except Exception as e:
            self.total_result.setText("Ошибка расчета")

    def show_histogram(self):
        try:
            self.figure.clear()
            ax = self.figure.add_subplot(111)

            # Получаем значения для гистограммы
            ndfl_value = float(self.ndfl_result.text()) if self.ndfl_result.text() else 0
            union_fee_value = float(self.union_fee_result.text()) if self.union_fee_result.text() else 0

            categories = ['НДФЛ', 'Профсоюзный взнос']
            values = [ndfl_value, union_fee_value]

            bars = ax.bar(categories, values, color=['skyblue', 'lightcoral'])

            # Добавляем подписи значений
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2., height,
                        f'{height:.2f}', ha='center', va='bottom')

            ax.set_ylabel('Сумма (руб.)')
            ax.set_title('Распределение удержаний')

            self.canvas.draw()

        except Exception as e:
            print(f"Ошибка построения гистограммы: {e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SalaryCalculator()
    window.show()
    sys.exit(app.exec_())