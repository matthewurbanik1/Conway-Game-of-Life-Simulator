import sys
import board
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QSpinBox, QHBoxLayout, QVBoxLayout, QLabel, QPushButton


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game of Life")
        self.setMinimumSize(500,400)

        layout = QVBoxLayout()

        control_layout = QHBoxLayout()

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

        control_layout.addLayout(height_layout)
        control_layout.addLayout(width_layout)

        create_button = QPushButton("Create board")
        run_button = QPushButton("Run board")
        control_layout.addWidget(create_button)
        control_layout.addWidget(run_button)

        self.board_widget = QLabel()
        self.board_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.board_widget.setTextFormat(Qt.TextFormat.PlainText) 
        self.board_widget.setFont(QFont("Monospace"))

        layout.addLayout(control_layout)
        layout.addWidget(self.board_widget)

        widget = QWidget()

        widget.setLayout(layout)
        
        self.setCentralWidget(widget)

        self.game_board = board.Board()

        create_button.clicked.connect(self.create_button_was_clicked)
        run_button.clicked.connect(self.run_button_was_clicked)

    def create_button_was_clicked(self):
        self.game_board.random_board()
        self.game_board.next_board_state()
        self.board_widget.setText(str(self.game_board))

    def run_button_was_clicked(self):
        self.game_board.next_board_state()
        if self.game_board.is_empty():
            self.board_widget.setText("All cells dead, terminating run")
        else:
            self.board_widget.setText(str(self.game_board))

app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()