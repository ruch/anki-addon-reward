# Anki Fun Rewards Add-on (UPDATED)
# Displays tween-appropriate trivia reward cards based on study milestones AND rating patterns
# Now includes anti-gaming logic that rewards genuine learning, not button clicking

import json
import os
from pathlib import Path
from aqt import mw, gui_hooks
from aqt.qt import *
from .reward_tracker import RewardTracker  # Use v2 with rating rewards
from .trivia_manager import TriviaManager
from .ui_components import show_reward_card, show_stats_widget

# Initialize add-on
addon_path = Path(__file__).parent
config_path = addon_path / "config.json"

# Load configuration
def load_config():
    default_config = {
        "enable_rewards": True,
        "enable_rating_rewards": True,
        "daily_milestones": [10, 25, 50],
        "weekly_milestones": [50, 150, 300],
        "min_accuracy_for_reward": 75,
        "high_accuracy_threshold": 90,
        "streak_bonus_enabled": True,
        "reward_deck_name": "Reward Trivia",
        "show_animations": True,
        "debug_mode": False,
        "rating_reward_types": {
            "hard_conquered": True,
            "consistency_streak": True,
            "accuracy_improvement": True,
            "hard_material": True,
            "mastery_review": True
        },
        "rating_thresholds": {
            "consistency_streak_length": 5,
            "hard_card_count": 3,
            "accuracy_threshold": 75,
            "accuracy_improvement_min_percent": 5,
            "mastery_easy_count": 3
        },
        "frequency_limits": {
            "max_consistency_rewards_per_session": 2,
            "max_mastery_rewards_per_week": 3,
            "accuracy_improvement_once_per_week": True
        }
    }
    
    if config_path.exists():
        try:
            with open(config_path, 'r') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        except Exception as e:
            print(f"Error loading config: {e}")
    else:
        # Save default config
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
    
    return default_config

# Global instances
config = load_config()
reward_tracker = RewardTracker(mw.col, config)
trivia_manager = TriviaManager(addon_path / "data" / "trivia_questions.json", mw.col, config)

# Pending rewards
mw.reward_card_pending = None

# Hook into Anki's card review process
def on_card_will_show(text, card, kind):
    """Called right before a card is shown for review"""
    if not config["enable_rewards"]:
        return text
    
    # Update tracker with card info
    reward_tracker.on_card_shown(card)
    
    return text

def on_card_answer(reviewer, card, ease):
    """
    Called when user answers a card.
    reviewer: the reviewer object
    card: the card being answered
    ease: 1=Again, 2=Hard, 3=Good, 4=Easy
    """
    if not config["enable_rewards"]:
        return
    
    # Track the answer (milestone-based rewards)
    is_correct = ease > 1
    reward_tracker.on_card_answered(card, ease)
    
    # Check for RATING-BASED rewards (new feature)
    # These reward learning patterns, not button clicking
    if config.get("enable_rating_rewards", True):
        should_reward, reward_type = reward_tracker.should_show_rating_based_reward(
            card.id,
            ease
        )
        
        if should_reward:
            reward_card = trivia_manager.get_reward_card()
            if reward_card:
                show_reward_card(mw, reward_card, reward_type)
                reward_tracker.mark_reward_shown()
                
                if config["debug_mode"]:
                    print(f"Rating-based reward shown: {reward_type}")
    
    # Check for MILESTONE-BASED rewards (original feature)
    if reward_tracker.should_show_reward():
        reward_card = trivia_manager.get_reward_card()
        if reward_card:
            show_reward_card(mw, reward_card, "milestone")
            reward_tracker.mark_reward_shown()
            
            if config["debug_mode"]:
                print(f"Milestone-based reward shown")

def on_reviewer_show(reviewer):
    """Called when reviewer is shown"""
    if reward_tracker.should_show_weekly_reward():
        reward_tracker.mark_weekly_reward_shown()

# Register hooks
gui_hooks.card_will_show.append(on_card_will_show)
gui_hooks.reviewer_did_answer_card.append(on_card_answer)
gui_hooks.reviewer_did_show_question.append(on_reviewer_show)

# Add menu action for stats
def show_stats_dialog():
    """Display statistics and reward information"""
    stats = reward_tracker.get_stats()
    message = f"""
🎯 Fun Rewards Statistics
━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 TODAY'S SESSION
Cards studied: {stats['daily_count']}
Accuracy: {stats['daily_accuracy']:.1f}%
Current streak: {stats['current_streak']}

📈 THIS WEEK
Cards studied: {stats['weekly_count']}
Accuracy: {stats['weekly_accuracy']:.1f}%

🏆 LIFETIME
Total rewards: {stats['total_rewards']}
Total cards: {stats['lifetime_cards']}
Lifetime accuracy: {stats['lifetime_accuracy']:.1f}%

✨ REWARD TYPES ENABLED:
  • Milestone rewards (10, 25, 50 cards)
  • Hard card conquered rewards
  • Consistency streak rewards
  • Accuracy improvement rewards
  • Hard material progress rewards
  • Mastery review rewards
    """
    
    mw.msgBox(message, title="Fun Rewards Stats 🎁")

action = QAction(mw)
action.setText("Fun Rewards Stats 📊")
action.triggered.connect(show_stats_dialog)
mw.form.menuTools.addAction(action)

# Debug info on startup
if config["debug_mode"]:
    print(f"\n{'='*50}")
    print(f"Fun Rewards Add-on loaded successfully")
    print(f"{'='*50}")
    print(f"Milestone-based rewards: {config['enable_rewards']}")
    print(f"Rating-based rewards: {config.get('enable_rating_rewards', False)}")
    print(f"Enabled reward types:")
    for reward_type, enabled in config.get("rating_reward_types", {}).items():
        status = "✓" if enabled else "✗"
        print(f"  {status} {reward_type}")
    print(f"Debug info enabled\n")

# Welcome message
def show_welcome():
    """Show welcome dialog on first load"""
    welcome_text = """
🎉 Welcome to Fun Rewards!

This add-on rewards GENUINE LEARNING, not button clicking.

📚 HOW IT WORKS:
1. Study normally with Anki
2. Get rewards based on:
   • Daily/weekly milestones (10, 25, 50 cards)
   • Hard card progress (studying difficult cards)
   • Consistency (maintaining good accuracy)
   • Accuracy improvement (getting better over time)
   • Long-term mastery (proven retention)

✨ ANTI-GAMING FEATURES:
Rewards are based on learning patterns, not individual ratings.
You can't game the system—rewards require actual studying!

🚀 GET STARTED:
Just study normally. Rewards appear automatically when you:
- Hit daily study targets
- Show progress on difficult cards
- Build consistent performance
- Improve your accuracy over time
- Demonstrate long-term mastery

Enjoy! 🎁
    """
    
    mw.msgBox(welcome_text, title="Fun Rewards - Learn More! 🎯")

# Uncomment to show on first load
# show_welcome()
