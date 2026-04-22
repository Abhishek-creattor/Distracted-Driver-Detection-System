import pandas as pd
from PyQt5.QtWidgets import *
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt

LOG_FILE = "data/logs.xlsx"

class ChartWidget(QWidget):
    def __init__(self, email):
        super().__init__()

        layout = QVBoxLayout()

        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)

        layout.addWidget(self.canvas)
        self.setLayout(layout)

        self.plot(email)

    def plot(self, email):
        df = pd.read_excel(LOG_FILE)

        df = df[df["Email"] == email]

        if df.empty:
            return

        counts = df["Event"].value_counts()

        self.figure.clear()
        ax = self.figure.add_subplot(111)

        counts.plot(kind='bar', ax=ax)

        ax.set_title("Driver Events")
        ax.set_xlabel("Event")
        ax.set_ylabel("Count")

        self.canvas.draw()