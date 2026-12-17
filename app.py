import sys
from copy import deepcopy
from pathlib import Path
from board import Board
from PyQt6.QtCore import QRegularExpression, Qt, QTimer, QSize, QPoint
from PyQt6.QtGui import QAction, QColor, QPainter, QRegularExpressionValidator
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QMessageBox,
    QMenu,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)


class BoardWidget(QWidget):
    """Widget for displaying the board"""
    cell_size = 24
    gap = 3

    def __init__(self, game_board):
        super().__init__()
        self.game_board = game_board
        self._draw_value = True
        self.setMouseTracking(True)

    def sizeHint(self):
        rows = len(self.game_board.board)
        cols = len(self.game_board.board[0]) if rows else 0

        width = cols * (self.cell_size + self.gap) - self.gap
        height = rows * (self.cell_size + self.gap) - self.gap
        return QSize(width + (self.cell_size * 4), height + (self.cell_size * 4))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setPen(Qt.PenStyle.NoPen)

        self.offset = self.cell_size * 2

        for r, row in enumerate(self.game_board.board):
            for c, cell in enumerate(row):
                painter.setBrush(QColor("#dddddd") if cell else QColor("#4E4E4E"))
                x = (c * (self.cell_size + self.gap)) + self.offset
                y = (r * (self.cell_size + self.gap)) + self.offset
                painter.drawRect(x, y, self.cell_size, self.cell_size)

    def _set_cell(self, row, col):
        self.game_board.board[row][col] = self._draw_value
        self.update()

    def _cell_at(self, pos):
        if pos.x() < 0 or pos.y() < 0:
            return None, None
        
        stride = self.cell_size + self.gap

        col, x_in_cell = divmod(pos.x(), stride)
        row, y_in_cell = divmod(pos.y(), stride)

        if x_in_cell >= self.cell_size or y_in_cell >= self.cell_size:
            return None, None

        if row >= self.game_board.height or col >= self.game_board.width:
            return None, None

        return row, col
    
    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return

        pos = event.position().toPoint()
        adjusted_pos = QPoint(pos.x() - self.offset, pos.y() - self.offset)
        row, col = self._cell_at(adjusted_pos)
        if row is not None:
            self._draw_value = not self.game_board.board[row][col]
            self._set_cell(row, col)

    def mouseMoveEvent(self, event):
        if event.buttons() != Qt.MouseButton.LeftButton:
            return
        
        pos = event.position().toPoint()
        adjusted_pos = QPoint(pos.x() - self.offset, pos.y() - self.offset)
        row, col = self._cell_at(adjusted_pos)
        if row is not None:
            self._set_cell(row, col)

    def update_board(self, window):
        self.update()
        self.updateGeometry()
        window.setMinimumHeight(self.sizeHint().height() + (self.cell_size * 4))
        window.setMinimumWidth(max(self.sizeHint().width() + (self.cell_size * 4), 600))

class SaveDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Enter board name:")
        self.setFixedSize(200,70)

        dlg_layout = QVBoxLayout()
        self.name_entry = QLineEdit()
        dlg_layout.addWidget(self.name_entry)

        self.setLayout(dlg_layout)

        self.name_entry.returnPressed.connect(self.board_name_was_entered)

    def board_name_was_entered(self):
        self.accept()

class InvalidBoardException(Exception):
    pass

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game of Life")
        self.setMinimumSize(600,400)
        self.setMouseTracking(True)

        self.boards_dir = Path(__file__).resolve().parent / "boards"
        self.boards_dir.mkdir(exist_ok=True)

        board_settings_layout = QVBoxLayout()

        control_layout = QHBoxLayout()

        """Height control"""
        height_layout = QHBoxLayout()
        height_layout.setSpacing(0)
        self.height_box = QSpinBox()
        self.height_box.setMinimum(3)
        self.height_box.setMaximum(30)
        height_layout.addWidget(QLabel("Height:"))
        height_layout.addWidget(self.height_box)

        """Width control"""
        width_layout = QHBoxLayout()
        width_layout.setSpacing(0)
        self.width_box = QSpinBox()
        self.width_box.setMinimum(3)
        self.width_box.setMaximum(50)
        width_layout.addWidget(QLabel("Width:"))
        width_layout.addWidget(self.width_box)

        control_layout.addLayout(height_layout)
        control_layout.addLayout(width_layout)

        """Board controls layout"""
        empty_button = QPushButton("Empty board")
        random_button = QPushButton("Random board")
        step_button = QPushButton("Step")
        self.run_button = QPushButton("Run")
        self.run_button.setCheckable(True)
        control_layout.addWidget(empty_button)
        control_layout.addWidget(random_button)
        control_layout.addWidget(step_button)
        control_layout.addWidget(self.run_button)

        board_settings_layout.addLayout(control_layout)

        """Game board widget"""
        self.game_board = Board()
        self.board_widget = BoardWidget(self.game_board)
        board_settings_layout.addWidget(
            self.board_widget, alignment=Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter
            )

        self.board_settings_widget = QWidget()
        self.board_settings_widget.setLayout(board_settings_layout)

        rules_settings_layout = QVBoxLayout()

        """Rules display layout"""
        nums_display_layout = QHBoxLayout()
        birth_nums = "".join([str(x) + ", " for x in self.game_board.birth_nums])[:-2]
        survive_nums = "".join([str(x) + ", " for x in self.game_board.survive_nums])[:-2]
        self.birth_display = QLabel("Birth numbers: " + birth_nums)
        self.survive_display = QLabel("Survival numbers: " + survive_nums)
        nums_display_layout.addWidget(self.birth_display)
        nums_display_layout.addWidget(self.survive_display)
        rules_settings_layout.addLayout(nums_display_layout)

        explanation_widget = QLabel("Enter a series of number seperated by commas (e.g. 2,3)")
        rules_settings_layout.addWidget(
            explanation_widget, alignment=Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter
            )

        """Rules edit boxes"""
        rules_edit_layout = QHBoxLayout()
        self.edit_birth_box = QLineEdit()
        self.edit_survive_box = QLineEdit()

        pattern = QRegularExpression(r"(?:[0-8](?:\s*,\s*[0-8])*)?")
        validator = QRegularExpressionValidator(pattern, self)

        self.edit_birth_box.setInputMask("")
        self.edit_birth_box.setValidator(validator)

        self.edit_survive_box.setInputMask("")
        self.edit_survive_box.setValidator(validator)

        rules_edit_layout.addWidget(self.edit_birth_box)
        rules_edit_layout.addWidget(self.edit_survive_box)
        rules_settings_layout.addLayout(rules_edit_layout)
        
        self.rules_settings_widget = QWidget()
        self.rules_settings_widget.setLayout(rules_settings_layout)

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.addWidget(self.board_settings_widget)
        self.stacked_widget.addWidget(self.rules_settings_widget)
        self.setCentralWidget(self.stacked_widget)

        """Toolbar"""
        menu = self.menuBar()

        board_settings_button = QAction("Board", self)
        board_settings_button.triggered.connect(self.board_settings_button_was_clicked)
        menu.addAction(board_settings_button)

        save_button = QAction("Save", self)
        save_button.triggered.connect(self.save_menu_button_was_clicked)
        menu.addAction(save_button)

        load_menu = QMenu("Load", self)
        menu.addMenu(load_menu)
        load_menu.aboutToShow.connect(self.load_menu_button_was_clicked)

        rules_settings_button = QAction("Rules", self)
        rules_settings_button.triggered.connect(self.rules_settings_button_was_clicked)
        menu.addAction(rules_settings_button)

        empty_button.clicked.connect(self.empty_button_was_clicked)
        random_button.clicked.connect(self.random_button_was_clicked)
        step_button.clicked.connect(self.step_button_was_clicked)
        self.run_button.clicked.connect(self.run_button_was_toggled)
        self.edit_birth_box.returnPressed.connect(self.birth_numbers_were_updated)
        self.edit_survive_box.returnPressed.connect(self.survive_numbers_were_updated)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance_board)

    def empty_button_was_clicked(self):
        self.game_board.reset(self.height_box.value(), self.width_box.value())
        self.board_widget.update_board(self)

    def random_button_was_clicked(self):
        if self.timer.isActive():
            self.run_button_was_toggled(False)

        self.game_board.reset(self.height_box.value(), self.width_box.value())
        self.game_board.random_board()
        self.board_widget.update_board(self)

    def step_button_was_clicked(self): 
        self.game_board.next_board_state()
        self.board_widget.update()

    def run_button_was_toggled(self,checked):
        self.run_button.setChecked(checked)
        if checked:
            self.run_button.setText("Stop")
            self.timer.start(500)
        else:
            self.run_button.setText("Run")
            self.timer.stop()
 
    def advance_board(self):
        if self.game_board.is_empty():
            self.run_button_was_toggled(False)
            return

        self.step_button_was_clicked()

    def board_settings_button_was_clicked(self):
        self.stacked_widget.setCurrentWidget(self.board_settings_widget)

    def save_menu_button_was_clicked(self):
        dlg = SaveDialog()

        resp = dlg.exec()

        if resp == QDialog.DialogCode.Accepted:
            name = dlg.name_entry.text()

            with (self.boards_dir / f"{name}.txt").open("w") as f:
                f.write(f"{self.game_board.height}x{self.game_board.width}\n")

                f.write(f"B{"".join([str(num) for num in self.game_board.birth_nums])}/S{"".join([str(num) for num in self.game_board.survive_nums])}\n")

                f.writelines("\n".join("".join("O" if cell else "X" for cell in row)
                          for row in self.game_board.board))

    def load_menu_button_was_clicked(self):
        load_menu = self.sender()
        load_menu.clear()

        for file in self.boards_dir.iterdir():
            load_menu.addAction(file.name, self.file_was_clicked)

    def restore_previous_state(self,prev_board,prev_height,prev_weight):
        self.game_board = prev_board
        self.board_widget.game_board = self.game_board
        self.height_box.setValue(prev_height)
        self.width_box.setValue(prev_weight)

    def file_was_clicked(self):
        action = self.sender()
        file_name = action.text()

        try: 
            prev_board = deepcopy(self.game_board)
            prev_height, prev_weight = self.height_box.value(), self.width_box.value()

            with (self.boards_dir / file_name).open("r") as f:
                content = f.readlines()

                dimensions = content[0].split("x")

                height, width = int(dimensions[0]), int(dimensions[1])
                height = max(min(height, 30), 3)
                width = max(min(width, 50), 3)
                self.game_board.reset(height, width)
                self.height_box.setValue(height)
                self.width_box.setValue(width)

                self.game_board.birth_nums = set()
                for i, char in enumerate(content[1][1:]):
                    if char == "/":
                        break

                    self.game_board.birth_nums.add(int(char))

                self.game_board.survive_nums = set()
                for char in content[1][i+3:-1]:
                    self.game_board.survive_nums.add(int(char))

                saved_board = content[2:]
                if len(saved_board) > height:
                    raise InvalidBoardException(f"More rows ({len(saved_board)}) than expected ({height})")

                if len(saved_board) < height:
                    raise InvalidBoardException(f"Less rows ({len(saved_board)}) than expected ({height})")
                
                for i in range(len(saved_board)):
                    if len(saved_board[i]) - 1 > width:
                        raise InvalidBoardException(f"Row {i} longer than expected")
                    
                    for j in range(len(saved_board[0])-1):
                        if saved_board[i][j] not in ("X", "O"):
                            raise InvalidBoardException(f"Unexpected character at row {i} and column {j}")
                        
                        self.game_board.board[i][j] = True if saved_board[i][j] == "O" else False

        except IndexError as e:
            QMessageBox.critical(
                self,
                "Error",
                f"The selected file could not be read: Empty file",
                buttons = QMessageBox.StandardButton.Ok
            )
            self.restore_previous_state(prev_board, prev_height, prev_weight)     

        except ValueError as e:
            QMessageBox.critical(
                self,
                "Error",
                f"The selected file could not be read: Invalid dimensions and/or rules format",
                buttons = QMessageBox.StandardButton.Ok
            )
            self.restore_previous_state(prev_board, prev_height, prev_weight)   
                    
        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"The selected file could not be read: {e}",
                buttons = QMessageBox.StandardButton.Ok
            )
            self.restore_previous_state(prev_board, prev_height, prev_weight)

        self.run_button_was_toggled(False)
        self.board_widget.update_board(self)

        updated_births = "Birth numbers: " + "".join([str(x) + ", " for x in self.game_board.birth_nums])[:-2]
        self.birth_display.setText(updated_births)

        updated_survivals = "Survival numbers: " + "".join([str(x) + ", " for x in self.game_board.survive_nums])[:-2]
        self.survive_display.setText(updated_survivals)

    def rules_settings_button_was_clicked(self):
        self.stacked_widget.setCurrentWidget(self.rules_settings_widget)

    def parse_counts(self, text):
        return {int(value.strip()) for value in text.split(",") if value.strip()}

    def birth_numbers_were_updated(self):
        self.game_board.birth_nums = self.parse_counts(self.edit_birth_box.text())
        updated_text = "Birth numbers: " + "".join([str(x) + ", " for x in self.game_board.birth_nums])[:-2]
        self.birth_display.setText(updated_text)

    def survive_numbers_were_updated(self):
        self.game_board.survive_nums = self.parse_counts(self.edit_survive_box.text())
        updated_text = "Survival numbers: " + "".join([str(x) + ", " for x in self.game_board.survive_nums])[:-2]
        self.survive_display.setText(updated_text)

app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()