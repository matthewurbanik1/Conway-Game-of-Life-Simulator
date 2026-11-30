import sys
import board
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QSpinBox, QHBoxLayout, QLabel, QPushButton, QStackedLayout


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game of Life")
        self.setMinimumSize(500,400)

        layout = QHBoxLayout()

        height_layout = QHBoxLayout()
        height_layout.setSpacing(0)
        self.height_box = QSpinBox()
        self.height_box.setMinimum(3)
        height_layout.addWidget(QLabel("Height:"))
        height_layout.addWidget(self.height_box)
    

        width_layout = QHBoxLayout()
        width_layout.setSpacing(0)
        self.width_box = QSpinBox()
        self.width_box.setMinimum(3)
        width_layout.addWidget(QLabel("Width:"))
        width_layout.addWidget(self.width_box)

        layout.addLayout(height_layout)
        layout.addLayout(width_layout)
        button = QPushButton("Create board")
        layout.addWidget(button)

        widget = QWidget()

        widget.setLayout(layout)
        
        self.setCentralWidget(widget)

        button.clicked.connect(self.the_button_was_clicked)

    def the_button_was_clicked(self):
        game_board = board.Board(self.height_box.value(),self.width_box.value())
        game_board.random_board()
        game_board.run()

app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()