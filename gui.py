"""
Professional PyQt6 GUI for AI Snake Battle Arena
Handles all visual rendering, menus, and user interaction
"""

import sys
import json
from typing import Optional, Tuple, Dict, List
from enum import Enum
from pathlib import Path
import threading
import time

from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject, QSize, QPoint, QRect
from PyQt6.QtGui import (
    QColor, QPainter, QFont, QBrush, QPen, QLinearGradient,
    QRadialGradient, QIcon, QPixmap, QImage
)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QComboBox, QSpinBox, QSlider, QGridLayout,
    QFrame, QSizePolicy, QProgressBar, QTabWidget, QCheckBox, QStackedWidget
)

from game import GameEngine, GameState, Direction, PlayerType, DifficultyLevel, ThinkingStyle
from algorithms import AlgorithmType, SnakeAI


class UIState(Enum):
    """Application UI states"""
    MAIN_MENU = "main_menu"
    GAME_MODE_SELECT = "game_mode_select"
    ALGORITHM_SELECT = "algorithm_select"
    ADVANCED_SETTINGS = "advanced_settings"
    SETTINGS = "settings"
    GAME = "game"
    GAME_OVER = "game_over"
    PAUSE = "pause"


class GameSignals(QObject):
    """Signals for game events"""
    update_display = pyqtSignal()
    game_over = pyqtSignal(int)


class GameCanvas(QFrame):
    """Main game rendering canvas"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.game_engine = None
        self.ai_player1 = None
        self.ai_player2 = None
        self.cell_size = 20
        self.show_ai_visualization = True
        self.setStyleSheet("background-color: #0a0e27;")
        self.setMinimumSize(600, 600)

    def set_game_engine(self, engine: GameEngine):
        """Set the game engine"""
        self.game_engine = engine

    def set_ai_players(self, ai1: SnakeAI, ai2: SnakeAI):
        """Set AI players"""
        self.ai_player1 = ai1
        self.ai_player2 = ai2

    def paintEvent(self, event):
        """Render game canvas"""
        if not self.game_engine:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw background
        self._draw_background(painter)

        # Draw grid
        self._draw_grid(painter)

        # Draw game elements
        self._draw_fruits(painter)
        self._draw_snakes(painter)

        # Draw HUD
        self._draw_hud(painter)

    def _draw_background(self, painter: QPainter):
        """Draw gradient background"""
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor(10, 14, 39))
        gradient.setColorAt(1, QColor(20, 25, 55))
        painter.fillRect(self.rect(), gradient)

    def _draw_grid(self, painter: QPainter):
        """Draw game grid"""
        grid_width = self.game_engine.grid_width
        grid_height = self.game_engine.grid_height
        cell_w = self.width() / grid_width
        cell_h = (self.height() - 100) / grid_height

        pen = QPen(QColor(50, 60, 100), 0.5)
        painter.setPen(pen)

        # Vertical lines
        for i in range(grid_width + 1):
            x = i * cell_w
            painter.drawLine(int(x), 0, int(x), int(self.height() - 100))

        # Horizontal lines
        for i in range(grid_height + 1):
            y = i * cell_h
            painter.drawLine(0, int(y), self.width(), int(y))

    def _draw_fruits(self, painter: QPainter):
        """Draw fruits"""
        grid_width = self.game_engine.grid_width
        grid_height = self.game_engine.grid_height
        cell_w = self.width() / grid_width
        cell_h = (self.height() - 100) / grid_height

        for fruit_x, fruit_y in self.game_engine.fruits:
            x = fruit_x * cell_w
            y = fruit_y * cell_h

            # Glow effect
            glow_radius = 8
            gradient = QRadialGradient(int(x + cell_w / 2), int(y + cell_h / 2), glow_radius)
            gradient.setColorAt(0, QColor(255, 100, 50, 200))
            gradient.setColorAt(1, QColor(255, 100, 50, 0))
            painter.fillRect(int(x - glow_radius), int(y - glow_radius),
                           int(cell_w + 2 * glow_radius), int(cell_h + 2 * glow_radius),
                           gradient)

            # Fruit
            painter.fillRect(int(x + 2), int(y + 2), int(cell_w - 4), int(cell_h - 4),
                           QColor(255, 100, 50))

    def _draw_snakes(self, painter: QPainter):
        """Draw snakes with color coding"""
        grid_width = self.game_engine.grid_width
        grid_height = self.game_engine.grid_height
        cell_w = self.width() / grid_width
        cell_h = (self.height() - 100) / grid_height

        # Draw Snake 1 (Green/Cyan)
        self._draw_snake(painter, self.game_engine.snake1, QColor(0, 255, 150),
                        QColor(0, 180, 100), cell_w, cell_h)

        # Draw Snake 2 (Purple/Magenta)
        self._draw_snake(painter, self.game_engine.snake2, QColor(200, 50, 255),
                        QColor(150, 20, 200), cell_w, cell_h)

    def _draw_snake(self, painter: QPainter, snake, head_color: QColor,
                   body_color: QColor, cell_w: float, cell_h: float):
        """Draw a single snake"""
        if not snake.is_alive:
            return

        body_segments = list(snake.body)

        # Draw body
        for i in range(1, len(body_segments)):
            x = body_segments[i][0] * cell_w
            y = body_segments[i][1] * cell_h

            # Gradient based on distance from head
            alpha = int(255 * (1 - i / len(body_segments)))
            color = QColor(body_color)
            color.setAlpha(alpha)

            painter.fillRect(int(x + 1), int(y + 1), int(cell_w - 2), int(cell_h - 2),
                           color)

        # Draw head with glow
        if body_segments:
            head_x, head_y = body_segments[0]
            x = head_x * cell_w
            y = head_y * cell_h

            # Head glow
            glow = QRadialGradient(int(x + cell_w / 2), int(y + cell_h / 2), 15)
            glow.setColorAt(0, QColor(head_color.red(), head_color.green(),
                                     head_color.blue(), 150))
            glow.setColorAt(1, QColor(head_color.red(), head_color.green(),
                                     head_color.blue(), 0))
            painter.fillRect(int(x - 10), int(y - 10), int(cell_w + 20), int(cell_h + 20),
                           glow)

            # Head
            painter.fillRect(int(x + 1), int(y + 1), int(cell_w - 2), int(cell_h - 2),
                           head_color)

    def _draw_hud(self, painter: QPainter):
        """Draw heads-up display"""
        hud_y = self.height() - 95
        font = QFont("Arial", 10)
        painter.setFont(font)
        painter.setPen(QPen(QColor(100, 200, 255)))

        # Snake 1 info
        s1 = self.game_engine.snake1
        info1 = f"🟢 Snake 1 | Score: {s1.stats.score} | Length: {s1.stats.length} | Fruits: {s1.stats.fruits_eaten} | {self.game_engine.player1_algorithm}"
        painter.drawText(10, int(hud_y), info1)

        # Snake 2 info
        s2 = self.game_engine.snake2
        info2 = f"🟣 Snake 2 | Score: {s2.stats.score} | Length: {s2.stats.length} | Fruits: {s2.stats.fruits_eaten} | {self.game_engine.player2_algorithm}"
        painter.drawText(10, int(hud_y + 25), info2)

        # Game info
        time_str = f"Time: {self.game_engine.match_time:.1f}s | Speed: {self.game_engine.game_speed}"
        painter.drawText(10, int(hud_y + 50), time_str)

        # Difficulty and thinking style info
        diff1 = self.game_engine.player1_difficulty.name if self.game_engine.player1_type.value == "AI" else "N/A"
        think1 = self.game_engine.player1_thinking.value if self.game_engine.player1_type.value == "AI" else "N/A"
        
        diff2 = self.game_engine.player2_difficulty.name if self.game_engine.player2_type.value == "AI" else "N/A"
        think2 = self.game_engine.player2_thinking.value if self.game_engine.player2_type.value == "AI" else "N/A"
        
        settings_str = f"P1: Diff={diff1} Style={think1} | P2: Diff={diff2} Style={think2}"
        painter.drawText(10, int(hud_y + 75), settings_str)


class SnakeBattleGame(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Snake Battle Arena 🐍⚔️")
        self.setGeometry(100, 100, 1000, 900)
        self.setStyleSheet(self._get_stylesheet())

        # Game components
        self.game_engine = GameEngine()
        self.ai_player1 = SnakeAI(1, self.game_engine.grid_width, self.game_engine.grid_height)
        self.ai_player2 = SnakeAI(2, self.game_engine.grid_width, self.game_engine.grid_height)

        # UI state
        self.ui_state = UIState.MAIN_MENU
        self.selected_mode = None
        self.algorithm_selected = {}

        # Game timer
        self.game_timer = QTimer()
        self.game_timer.timeout.connect(self._game_loop)
        self.game_loop_speed = 50  # ms

        # Signals
        self.signals = GameSignals()
        self.signals.update_display.connect(self._update_display)

        # Central widget
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # Create stacked widget for screen management
        self.stacked_widget = QStackedWidget()
        
        # Container for menu screens
        self.menu_container = QWidget()
        self.menu_layout = QVBoxLayout(self.menu_container)
        self.menu_layout.setContentsMargins(0, 0, 0, 0)
        self.menu_layout.setSpacing(0)
        
        # Canvas (game screen)
        self.game_canvas = GameCanvas()
        self.game_canvas.set_game_engine(self.game_engine)
        
        # Add to stacked widget
        self.stacked_widget.addWidget(self.menu_container)
        self.stacked_widget.addWidget(self.game_canvas)
        self.main_layout.addWidget(self.stacked_widget)

        # Show main menu
        self._show_main_menu()

    def _get_stylesheet(self) -> str:
        """Get global stylesheet"""
        return """
        QMainWindow {
            background-color: #0a0e27;
        }
        QPushButton {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #00ff96, stop:1 #00cc77);
            color: #000;
            border: none;
            border-radius: 5px;
            padding: 10px;
            font-weight: bold;
            font-size: 12px;
        }
        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #00ffaa, stop:1 #00dd88);
        }
        QPushButton:pressed {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #00cc77, stop:1 #009955);
        }
        QLabel {
            color: #00ff96;
        }
        QComboBox, QSpinBox, QSlider {
            background-color: #1a1f3a;
            color: #00ff96;
            border: 2px solid #00ff96;
            border-radius: 3px;
            padding: 5px;
        }
        QComboBox QAbstractItemView {
            background-color: #1a1f3a;
            color: #00ff96;
            selection-background-color: #00ff96;
            selection-color: #000;
        }
        """

    def _show_main_menu(self):
        """Display main menu"""
        self.ui_state = UIState.MAIN_MENU
        self._clear_layout(self.menu_layout)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(50, 50, 50, 50)

        # Title
        title = QLabel("AI SNAKE BATTLE ARENA")
        title_font = QFont("Arial", 40, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Subtitle
        subtitle = QLabel("🐍 Advanced AI vs AI Combat 🐍")
        subtitle_font = QFont("Arial", 16)
        subtitle.setFont(subtitle_font)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(30)

        # Buttons
        btn_play = self._create_button("Play Game", self._show_game_mode_select)
        layout.addWidget(btn_play)

        btn_settings = self._create_button("Settings", self._show_settings)
        layout.addWidget(btn_settings)

        btn_quit = self._create_button("Quit", self.close)
        layout.addWidget(btn_quit)

        layout.addStretch()

        # Info
        info = QLabel("Choose your game mode and AI algorithms")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)

        self.menu_layout.addWidget(container)
        self.stacked_widget.setCurrentWidget(self.menu_container)

    def _show_game_mode_select(self):
        """Display game mode selection"""
        self.ui_state = UIState.GAME_MODE_SELECT
        self._clear_layout(self.menu_layout)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(50, 50, 50, 50)

        title = QLabel("SELECT GAME MODE")
        title_font = QFont("Arial", 24, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(30)

        # Game mode buttons
        btn_ai_vs_ai = self._create_button("AI vs AI", lambda: self._select_mode("ai_vs_ai"))
        layout.addWidget(btn_ai_vs_ai)

        btn_human_vs_ai = self._create_button("Human vs AI", lambda: self._select_mode("human_vs_ai"))
        layout.addWidget(btn_human_vs_ai)

        btn_human_vs_human = self._create_button("Human vs Human", lambda: self._select_mode("human_vs_human"))
        layout.addWidget(btn_human_vs_human)

        layout.addSpacing(20)

        btn_back = self._create_button("← Back", self._show_main_menu)
        layout.addWidget(btn_back)

        layout.addStretch()

        self.menu_layout.addWidget(container)
        self.stacked_widget.setCurrentWidget(self.menu_container)

    def _select_mode(self, mode: str):
        """Select game mode and proceed to algorithm selection"""
        self.selected_mode = mode

        # Set player types
        if mode == "ai_vs_ai":
            self.game_engine.player1_type = PlayerType.AI
            self.game_engine.player2_type = PlayerType.AI
        elif mode == "human_vs_ai":
            self.game_engine.player1_type = PlayerType.HUMAN
            self.game_engine.player2_type = PlayerType.AI
        else:  # human_vs_human
            self.game_engine.player1_type = PlayerType.HUMAN
            self.game_engine.player2_type = PlayerType.HUMAN

        self._show_algorithm_select()

    def _show_algorithm_select(self):
        """Display algorithm selection"""
        self.ui_state = UIState.ALGORITHM_SELECT
        self._clear_layout(self.menu_layout)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(50, 50, 50, 50)

        title = QLabel("SELECT AI ALGORITHMS")
        title_font = QFont("Arial", 24, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(20)

        # Player 1 algorithm
        if self.game_engine.player1_type == PlayerType.AI:
            layout.addWidget(QLabel("Player 1 (Snake 🟢) Algorithm:"))
            combo1 = QComboBox()
            for algo in AlgorithmType:
                combo1.addItem(algo.value)
            combo1.currentTextChanged.connect(lambda text: self._set_algorithm(1, text))
            layout.addWidget(combo1)
            layout.addSpacing(15)
        else:
            layout.addWidget(QLabel("Player 1 (Snake 🟢): Human Controlled"))
            layout.addSpacing(15)

        # Player 2 algorithm
        if self.game_engine.player2_type == PlayerType.AI:
            layout.addWidget(QLabel("Player 2 (Snake 🟣) Algorithm:"))
            combo2 = QComboBox()
            for algo in AlgorithmType:
                combo2.addItem(algo.value)
            combo2.setCurrentIndex(2)  # Default to A*
            combo2.currentTextChanged.connect(lambda text: self._set_algorithm(2, text))
            layout.addWidget(combo2)
            layout.addSpacing(15)
        else:
            layout.addWidget(QLabel("Player 2 (Snake 🟣): Human Controlled"))
            layout.addSpacing(15)

        layout.addSpacing(20)

        # Next button - go to advanced settings
        btn_next = self._create_button("⚙️ الإعدادات المتقدمة / Advanced Settings →", self._show_advanced_settings)
        layout.addWidget(btn_next)

        btn_back = self._create_button("← Back", self._show_game_mode_select)
        layout.addWidget(btn_back)

        layout.addStretch()

        self.menu_layout.addWidget(container)
        self.stacked_widget.setCurrentWidget(self.menu_container)

    def _set_algorithm(self, player: int, algo_name: str):
        """Set algorithm for a player"""
        try:
            algo = AlgorithmType[algo_name.upper().replace(" ", "_").replace("-", "_")]
            if player == 1:
                self.ai_player1.algorithm = algo
                self.game_engine.player1_algorithm = algo.value
            else:
                self.ai_player2.algorithm = algo
                self.game_engine.player2_algorithm = algo.value
        except (KeyError, ValueError):
            pass

    def _show_advanced_settings(self):
        """Display advanced player settings (صعوبة، طريقة التفكير، التحكم)"""
        self.ui_state = UIState.ADVANCED_SETTINGS
        # Advanced settings is shown inside the existing menu container.
        # Clearing main_layout would remove the stacked widget and break navigation.
        self._clear_layout(self.menu_layout)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(50, 50, 50, 50)

        title = QLabel("ADVANCED SETTINGS")
        title_font = QFont("Arial", 20, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(20)

        # Scroll area for better organization
        scroll = QTabWidget()
        scroll.setStyleSheet("""
            QTabWidget::pane { border: 2px solid #00ff96; }
            QTabBar::tab { background-color: #1a1f3a; color: #00ff96; padding: 8px; }
            QTabBar::tab:selected { background-color: #00ff96; color: #000; }
        """)

        # ==== Player 1 Settings ====
        tab1_widget = QWidget()
        tab1_layout = QVBoxLayout(tab1_widget)
        tab1_layout.setSpacing(15)

        if self.game_engine.player1_type == PlayerType.AI:
            tab1_layout.addWidget(QLabel("Player 1 (Snake 1) - Green Snake"))
            
            # Difficulty
            tab1_layout.addWidget(QLabel("Difficulty Level:"))
            diff1_combo = QComboBox()
            for level in DifficultyLevel:
                diff1_combo.addItem(f"{level.value} - {level.name}")
            diff1_combo.currentIndexChanged.connect(
                lambda i: setattr(self.game_engine, 'player1_difficulty', 
                                list(DifficultyLevel)[i])
            )
            tab1_layout.addWidget(diff1_combo)
            
            # Thinking style
            tab1_layout.addWidget(QLabel("Thinking Style:"))
            think1_combo = QComboBox()
            for style in ThinkingStyle:
                think1_combo.addItem(style.value)
            think1_combo.currentTextChanged.connect(
                lambda text: setattr(self.game_engine, 'player1_thinking',
                                   ThinkingStyle[text.upper()])
            )
            tab1_layout.addWidget(think1_combo)
        else:
            tab1_layout.addWidget(QLabel("Player 1 (Snake 1) - Human Controlled"))
            
            # Allow/Disallow control
            control1_check = QPushButton("[CONTROLLABLE]")
            control1_check.setCheckable(True)
            control1_check.setChecked(True)
            control1_check.clicked.connect(
                lambda checked: (
                    control1_check.setText("[CONTROLLABLE]" if checked else "[NOT CONTROLLABLE]"),
                    setattr(self.game_engine, 'player1_controllable', checked)
                )
            )
            tab1_layout.addWidget(control1_check)
            
            tab1_layout.addWidget(QLabel("\nControl Instructions:"))
            controls_text = QLabel("""
            UP:    Arrow Up / W
            DOWN:  Arrow Down / S
            LEFT:  Arrow Left / A
            RIGHT: Arrow Right / D
            """)
            controls_text.setStyleSheet("color: #00ff96; font-family: Courier;")
            tab1_layout.addWidget(controls_text)
        
        tab1_layout.addStretch()
        scroll.addTab(tab1_widget, "Player 1 (Green)")

        # ==== Player 2 Settings ====
        tab2_widget = QWidget()
        tab2_layout = QVBoxLayout(tab2_widget)
        tab2_layout.setSpacing(15)

        if self.game_engine.player2_type == PlayerType.AI:
            tab2_layout.addWidget(QLabel("Player 2 (Snake 2) - Purple Snake"))
            
            # Difficulty
            tab2_layout.addWidget(QLabel("Difficulty Level:"))
            diff2_combo = QComboBox()
            for level in DifficultyLevel:
                diff2_combo.addItem(f"{level.value} - {level.name}")
            diff2_combo.setCurrentIndex(1)  # Default to MEDIUM
            diff2_combo.currentIndexChanged.connect(
                lambda i: setattr(self.game_engine, 'player2_difficulty',
                                list(DifficultyLevel)[i])
            )
            tab2_layout.addWidget(diff2_combo)
            
            # Thinking style
            tab2_layout.addWidget(QLabel("Thinking Style:"))
            think2_combo = QComboBox()
            for style in ThinkingStyle:
                think2_combo.addItem(style.value)
            think2_combo.setCurrentIndex(2)  # Default to BALANCED
            think2_combo.currentTextChanged.connect(
                lambda text: setattr(self.game_engine, 'player2_thinking',
                                   ThinkingStyle[text.upper()])
            )
            tab2_layout.addWidget(think2_combo)
        else:
            tab2_layout.addWidget(QLabel("Player 2 (Snake 2) - Human Controlled"))
            
            # Allow/Disallow control
            control2_check = QPushButton("[CONTROLLABLE]")
            control2_check.setCheckable(True)
            control2_check.setChecked(True)
            control2_check.clicked.connect(
                lambda checked: (
                    control2_check.setText("[CONTROLLABLE]" if checked else "[NOT CONTROLLABLE]"),
                    setattr(self.game_engine, 'player2_controllable', checked)
                )
            )
            tab2_layout.addWidget(control2_check)
            
            tab2_layout.addWidget(QLabel("\nControl Instructions:"))
            controls_text2 = QLabel("""
            UP:    I
            DOWN:  K
            LEFT:  J
            RIGHT: L
            """)
            controls_text2.setStyleSheet("color: #00ff96; font-family: Courier;")
            tab2_layout.addWidget(controls_text2)
        
        tab2_layout.addStretch()
        scroll.addTab(tab2_widget, "Player 2 (Purple)")

        layout.addWidget(scroll)
        layout.addSpacing(20)

        # Game Settings
        tab3_widget = QWidget()
        tab3_layout = QVBoxLayout(tab3_widget)
        tab3_layout.setSpacing(15)

        tab3_layout.addWidget(QLabel("Game Settings"))
        
        # Map size
        map_layout = QHBoxLayout()
        tab3_layout.addWidget(QLabel("حجم الخريطة / Map Size:"))
        
        width_label = QLabel("العرض Width:")
        width_spin = QSpinBox()
        width_spin.setRange(8, 50)
        width_spin.setValue(self.game_engine.grid_width)
        width_spin.valueChanged.connect(
            lambda v: self.game_engine.resize_map(v, self.game_engine.grid_height)
        )
        map_layout.addWidget(width_label)
        map_layout.addWidget(width_spin)
        
        height_label = QLabel("Height:")
        height_spin = QSpinBox()
        height_spin.setRange(8, 50)
        height_spin.setValue(self.game_engine.grid_height)
        height_spin.valueChanged.connect(
            lambda v: self.game_engine.resize_map(self.game_engine.grid_width, v)
        )
        map_layout.addWidget(height_label)
        map_layout.addWidget(height_spin)
        
        tab3_layout.addLayout(map_layout)
        
        # Speed
        tab3_layout.addWidget(QLabel("Game Speed:"))
        speed_slider = QSlider(Qt.Orientation.Horizontal)
        speed_slider.setRange(1, 25)
        speed_slider.setValue(10)
        speed_slider.valueChanged.connect(self.game_engine.set_speed)
        tab3_layout.addWidget(speed_slider)
        
        speed_label = QLabel("Speed: 10")
        speed_slider.valueChanged.connect(lambda v: speed_label.setText(f"Speed: {v}"))
        tab3_layout.addWidget(speed_label)

        tab3_layout.addStretch()
        scroll.addTab(tab3_widget, "Game")

        layout.addSpacing(20)

        # Buttons
        btn_layout = QHBoxLayout()
        
        btn_start = self._create_button("START BATTLE", self._start_game)
        btn_layout.addWidget(btn_start)
        
        btn_back = self._create_button("BACK", self._show_algorithm_select)
        btn_layout.addWidget(btn_back)
        
        layout.addLayout(btn_layout)

        self.menu_layout.addWidget(container)
        self.stacked_widget.setCurrentWidget(self.menu_container)

    def _show_settings(self):
        """Display settings menu"""
        self.ui_state = UIState.SETTINGS
        self._clear_layout(self.menu_layout)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(50, 50, 50, 50)

        title = QLabel("SETTINGS")
        title_font = QFont("Arial", 24, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(20)

        # Map size
        layout.addWidget(QLabel("Map Size:"))
        layout_map = QHBoxLayout()
        width_spin = QSpinBox()
        width_spin.setRange(8, 50)
        width_spin.setValue(self.game_engine.grid_width)
        width_spin.valueChanged.connect(
            lambda v: self.game_engine.resize_map(v, self.game_engine.grid_height)
        )
        layout_map.addWidget(QLabel("Width:"))
        layout_map.addWidget(width_spin)

        height_spin = QSpinBox()
        height_spin.setRange(8, 50)
        height_spin.setValue(self.game_engine.grid_height)
        height_spin.valueChanged.connect(
            lambda v: self.game_engine.resize_map(self.game_engine.grid_width, v)
        )
        layout_map.addWidget(QLabel("Height:"))
        layout_map.addWidget(height_spin)
        layout.addLayout(layout_map)

        layout.addSpacing(20)

        # Speed
        layout.addWidget(QLabel("Game Speed:"))
        speed_slider = QSlider(Qt.Orientation.Horizontal)
        speed_slider.setRange(1, 25)
        speed_slider.setValue(10)
        speed_slider.valueChanged.connect(self.game_engine.set_speed)
        layout.addWidget(speed_slider)

        layout.addSpacing(20)

        # Back button
        btn_back = self._create_button("← Back to Menu", self._show_main_menu)
        layout.addWidget(btn_back)

        layout.addStretch()

        self.menu_layout.addWidget(container)
        self.stacked_widget.setCurrentWidget(self.menu_container)

    def _start_game(self):
        """Start the game"""
        self.ui_state = UIState.GAME
        self.game_engine.reset_match()
        self.game_canvas.set_ai_players(self.ai_player1, self.ai_player2)
        
        self.stacked_widget.setCurrentWidget(self.game_canvas)
        
        self.game_timer.start(self.game_loop_speed)
        self.setFocus()

    def _game_loop(self):
        """Main game loop"""
        if not self.game_engine or self.game_engine.match_over:
            self.game_timer.stop()
            self._show_game_over()
            return

        # Update AI settings
        self.ai_player1.difficulty = self.game_engine.player1_difficulty.value
        self.ai_player1.thinking_style = self.game_engine.player1_thinking.value.lower()
        self.ai_player2.difficulty = self.game_engine.player2_difficulty.value
        self.ai_player2.thinking_style = self.game_engine.player2_thinking.value.lower()

        # Get AI moves
        if self.game_engine.player1_type == PlayerType.AI and self.game_engine.snake1.is_alive:
            direction, decision = self.ai_player1.decide_move(
                self.game_engine.snake1.get_head(),
                self.game_engine.snake1.get_body_positions(),
                self.game_engine.snake2.get_head(),
                self.game_engine.snake2.get_body_positions(),
                self.game_engine.fruits,
            )
            self.game_engine.snake1.direction = Direction.from_vector(direction)
            self.game_engine.snake1.stats.nodes_explored = decision.nodes_explored
            self.game_engine.snake1.stats.search_depth = decision.search_depth
            self.game_engine.snake1.stats.ai_decision_time = decision.decision_time
        elif self.game_engine.player1_type == PlayerType.HUMAN and not self.game_engine.player1_controllable:
            # Human not controllable - use weak AI
            self.ai_player1.algorithm = AlgorithmType.GREEDY
            direction, _ = self.ai_player1.decide_move(
                self.game_engine.snake1.get_head(),
                self.game_engine.snake1.get_body_positions(),
                self.game_engine.snake2.get_head(),
                self.game_engine.snake2.get_body_positions(),
                self.game_engine.fruits,
            )
            self.game_engine.snake1.direction = Direction.from_vector(direction)

        if self.game_engine.player2_type == PlayerType.AI and self.game_engine.snake2.is_alive:
            direction, decision = self.ai_player2.decide_move(
                self.game_engine.snake2.get_head(),
                self.game_engine.snake2.get_body_positions(),
                self.game_engine.snake1.get_head(),
                self.game_engine.snake1.get_body_positions(),
                self.game_engine.fruits,
            )
            self.game_engine.snake2.direction = Direction.from_vector(direction)
            self.game_engine.snake2.stats.nodes_explored = decision.nodes_explored
            self.game_engine.snake2.stats.search_depth = decision.search_depth
            self.game_engine.snake2.stats.ai_decision_time = decision.decision_time
        elif self.game_engine.player2_type == PlayerType.HUMAN and not self.game_engine.player2_controllable:
            # Human not controllable - use weak AI
            self.ai_player2.algorithm = AlgorithmType.GREEDY
            direction, _ = self.ai_player2.decide_move(
                self.game_engine.snake2.get_head(),
                self.game_engine.snake2.get_body_positions(),
                self.game_engine.snake1.get_head(),
                self.game_engine.snake1.get_body_positions(),
                self.game_engine.fruits,
            )
            self.game_engine.snake2.direction = Direction.from_vector(direction)

        # Update game
        self.game_engine.update(self.game_loop_speed / 1000.0)

        # Gradually increase speed
        if self.game_engine.frame_count % 300 == 0:
            self.game_engine.increase_speed()

        self.game_canvas.update()

    def _show_game_over(self):
        """Display game over screen"""
        self.ui_state = UIState.GAME_OVER
        # Game over is displayed inside the menu container.
        self._clear_layout(self.menu_layout)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(20)
        layout.setContentsMargins(50, 50, 50, 50)

        title = QLabel("BATTLE OVER")
        title_font = QFont("Arial", 40, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(30)

        # Winner announcement
        if self.game_engine.winner == 1:
            winner_text = "🐍 SNAKE 1 VICTORIOUS 🐍"
        elif self.game_engine.winner == 2:
            winner_text = "🐍 SNAKE 2 VICTORIOUS 🐍"
        else:
            winner_text = "⚖️ IT'S A TIE ⚖️"

        winner_label = QLabel(winner_text)
        winner_font = QFont("Arial", 28, QFont.Weight.Bold)
        winner_label.setFont(winner_font)
        winner_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(winner_label)

        layout.addSpacing(20)

        # Statistics
        s1 = self.game_engine.snake1
        s2 = self.game_engine.snake2

        def _format_death_reason(snake) -> str:
            reason = (snake.stats.death_reason or "").strip().lower()
            if not reason:
                if snake.is_alive:
                    return "Still alive / مازال حي"
                return "Unknown / غير معروف"
            if reason == "opponent":
                return "Hit opponent / اصطدم بالخصم"
            if reason == "wall":
                return "Hit wall / اصطدم بالحيطة"
            if reason == "self":
                return "Hit self / اصطدم بنفسه"
            return reason

        stats_text = f"""
        SNAKE 1 STATISTICS:
        Score: {s1.stats.score} | Length: {s1.stats.length}
        Fruits Eaten: {s1.stats.fruits_eaten} | Survival Time: {s1.stats.survival_time:.1f}s
        Algorithm: {self.game_engine.player1_algorithm}
        Result: {'ALIVE' if s1.is_alive else 'LOST'} | Reason: {_format_death_reason(s1)}
        
        SNAKE 2 STATISTICS:
        Score: {s2.stats.score} | Length: {s2.stats.length}
        Fruits Eaten: {s2.stats.fruits_eaten} | Survival Time: {s2.stats.survival_time:.1f}s
        Algorithm: {self.game_engine.player2_algorithm}
        Result: {'ALIVE' if s2.is_alive else 'LOST'} | Reason: {_format_death_reason(s2)}
        
        MATCH DURATION: {self.game_engine.match_time:.1f} seconds
        """

        stats_label = QLabel(stats_text)
        stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        stats_font = QFont("Courier", 10)
        stats_label.setFont(stats_font)
        layout.addWidget(stats_label)

        layout.addSpacing(20)

        # Buttons
        btn_replay = self._create_button("Play Again", self._start_game)
        layout.addWidget(btn_replay)

        btn_menu = self._create_button("← Main Menu", self._show_main_menu)
        layout.addWidget(btn_menu)

        layout.addStretch()

        self.menu_layout.addWidget(container)
        self.stacked_widget.setCurrentWidget(self.menu_container)

    def _create_button(self, text: str, callback) -> QPushButton:
        """Create a styled button"""
        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(callback)
        button.setMinimumHeight(50)
        button.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        return button

    def _clear_layout(self, layout):
        """Clear all widgets from layout"""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _update_display(self):
        """Update display signal handler"""
        self.game_canvas.update()

    def keyPressEvent(self, event):
        """Handle keyboard input"""
        if event.isAutoRepeat():
            return

        key = event.key()

        if self.ui_state == UIState.GAME:
            # Player 1 controls (Arrow keys)
            if key == Qt.Key.Key_Up:
                self.game_engine.set_snake_direction(1, Direction.UP)
            elif key == Qt.Key.Key_Down:
                self.game_engine.set_snake_direction(1, Direction.DOWN)
            elif key == Qt.Key.Key_Left:
                self.game_engine.set_snake_direction(1, Direction.LEFT)
            elif key == Qt.Key.Key_Right:
                self.game_engine.set_snake_direction(1, Direction.RIGHT)

            # Player 2 controls (IJKL)
            elif key == Qt.Key.Key_I:
                self.game_engine.set_snake_direction(2, Direction.UP)
            elif key == Qt.Key.Key_K:
                self.game_engine.set_snake_direction(2, Direction.DOWN)
            elif key == Qt.Key.Key_J:
                self.game_engine.set_snake_direction(2, Direction.LEFT)
            elif key == Qt.Key.Key_L:
                self.game_engine.set_snake_direction(2, Direction.RIGHT)

            # Game controls
            elif key == Qt.Key.Key_Space:
                if self.game_engine.game_state == GameState.RUNNING:
                    self.game_engine.pause()
                else:
                    self.game_engine.resume()
            elif key == Qt.Key.Key_Escape:
                self.game_timer.stop()
                self._show_main_menu()
            elif key == Qt.Key.Key_R:
                self.game_timer.stop()
                self._start_game()


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    game = SnakeBattleGame()
    game.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
