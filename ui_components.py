# ui_components.py
# Handles UI elements, dialogs, and stats display

from aqt.qt import *
from aqt import mw

def show_reward_card(main_window, question_data, reward_type=None):
    """Display a celebration dialog with the reward trivia card"""
    dialog = QDialog(main_window)
    dialog.setWindowTitle("🎉 Congratulations! You Earned a Reward!")
    dialog.setMinimumWidth(500)
    dialog.setMinimumHeight(400)
    
    # Main layout
    layout = QVBoxLayout()
    
    # Celebration message
    celebration_label = QLabel("🎊 Great Progress! 🎊")
    celebration_font = celebration_label.font()
    celebration_font.setPointSize(16)
    celebration_font.setBold(True)
    celebration_label.setFont(celebration_font)
    celebration_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(celebration_label)
    
    # Separator
    layout.addSpacing(20)
    
    # Question display
    question_label = QLabel(question_data['question'])
    question_font = question_label.font()
    question_font.setPointSize(14)
    question_font.setBold(True)
    question_label.setFont(question_font)
    question_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    question_label.setWordWrap(True)
    layout.addWidget(question_label)
    
    layout.addSpacing(20)
    
    # Reveal button
    reveal_button = QPushButton("Click to Reveal Answer! 👇")
    reveal_button.setMinimumHeight(40)
    reveal_font = reveal_button.font()
    reveal_font.setPointSize(12)
    reveal_button.setFont(reveal_font)
    
    # Answer area (initially hidden)
    answer_area = QWidget()
    answer_layout = QVBoxLayout(answer_area)
    
    answer_label = QLabel(question_data['answer'])
    answer_font = answer_label.font()
    answer_font.setPointSize(12)
    answer_label.setFont(answer_font)
    answer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    answer_label.setWordWrap(True)
    answer_label.setTextFormat(Qt.TextFormat.RichText)  # Allow HTML in answers
    answer_layout.addWidget(answer_label)
    
    answer_area.setVisible(False)
    layout.addWidget(answer_area)
    
    # Toggle function
    def toggle_answer():
        is_visible = answer_area.isVisible()
        answer_area.setVisible(not is_visible)
        if not is_visible:
            reveal_button.setText("Hide Answer 👆")
        else:
            reveal_button.setText("Click to Reveal Answer! 👇")
    
    reveal_button.clicked.connect(toggle_answer)
    layout.addWidget(reveal_button)
    
    layout.addSpacing(20)
    
    # Motivational message
    motivation_label = QLabel(
        "You're doing amazing! Keep up the great work! 💪"
    )
    motivation_font = motivation_label.font()
    motivation_font.setPointSize(11)
    motivation_font.setItalic(True)
    motivation_label.setFont(motivation_font)
    motivation_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    motivation_label.setWordWrap(True)
    layout.addWidget(motivation_label)
    
    layout.addStretch()
    
    # Continue button
    continue_button = QPushButton("Continue Studying →")
    continue_button.setMinimumHeight(40)
    continue_font = continue_button.font()
    continue_font.setPointSize(12)
    continue_button.setFont(continue_font)
    continue_button.clicked.connect(dialog.accept)
    layout.addWidget(continue_button)
    
    dialog.setLayout(layout)
    
    # Show dialog
    dialog.exec()

def show_stats_widget(main_window, reward_tracker):
    """Create and display stats widget in reviewer"""
    try:
        # Get current stats
        stats = reward_tracker.get_stats()
        
        # Create a dockable widget (optional - can also be a sidebar widget)
        # This is a simplified version - full implementation would integrate with Anki's UI
        
        stats_text = f"""
        <b>Today's Progress:</b><br>
        Cards: {stats['daily_count']} | Accuracy: {stats['daily_accuracy']:.0f}%<br>
        Streak: {stats['current_streak']} ✨<br>
        <br>
        <b>This Week:</b><br>
        Cards: {stats['weekly_count']} | Accuracy: {stats['weekly_accuracy']:.0f}%<br>
        <br>
        <b>Rewards Earned:</b> {stats['total_rewards']} 🎁
        """
        
        return stats_text
    except Exception as e:
        print(f"Error creating stats widget: {e}")
        return ""

def show_weekly_reward_banner(main_window):
    """Display a special weekly reward banner"""
    dialog = QDialog(main_window)
    dialog.setWindowTitle("🏆 Weekly Reward Unlocked! 🏆")
    dialog.setMinimumWidth(500)
    dialog.setMinimumHeight(300)
    
    layout = QVBoxLayout()
    
    # Header
    header = QLabel("🏆 WEEKLY MILESTONE REACHED! 🏆")
    header_font = header.font()
    header_font.setPointSize(18)
    header_font.setBold(True)
    header.setFont(header_font)
    header.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(header)
    
    layout.addSpacing(20)
    
    # Message
    message = QLabel(
        "You've studied hard this week and earned a special weekly reward!<br>"
        "You're becoming a study master! 🌟"
    )
    message_font = message.font()
    message_font.setPointSize(13)
    message.setFont(message_font)
    message.setAlignment(Qt.AlignmentFlag.AlignCenter)
    message.setWordWrap(True)
    layout.addWidget(message)
    
    layout.addStretch()
    
    # Close button
    close_button = QPushButton("Awesome! Let's Keep Going 🚀")
    close_button.setMinimumHeight(40)
    close_font = close_button.font()
    close_font.setPointSize(12)
    close_button.setFont(close_font)
    close_button.clicked.connect(dialog.accept)
    layout.addWidget(close_button)
    
    dialog.setLayout(layout)
    dialog.exec()

# Color scheme for styling
REWARD_COLORS = {
    'background': '#FFF9E6',  # Light yellow
    'accent': '#FFD700',      # Gold
    'text': '#333333',        # Dark gray
    'success': '#4CAF50'      # Green
}

def apply_reward_style(widget):
    """Apply fun styling to a widget"""
    stylesheet = f"""
    QDialog {{
        background-color: {REWARD_COLORS['background']};
    }}
    QLabel {{
        color: {REWARD_COLORS['text']};
    }}
    QPushButton {{
        background-color: {REWARD_COLORS['accent']};
        color: {REWARD_COLORS['text']};
        border: none;
        border-radius: 5px;
        font-weight: bold;
        padding: 5px;
    }}
    QPushButton:hover {{
        background-color: #FFC700;
    }}
    """
    widget.setStyleSheet(stylesheet)
