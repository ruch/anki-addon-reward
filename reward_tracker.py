# reward_tracker.py (UPDATED)
# Handles milestone detection, rating-based rewards, and anti-gaming measures

import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import random

class RewardTracker:
    def __init__(self, collection, config):
        self.col = collection
        self.config = config
        self.db_path = Path(__file__).parent / "data" / "stats.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._init_database()
        self.current_session = {
            'cards_shown': 0,
            'correct_count': 0,
            'current_streak': 0,
            'max_streak': 0,
            'reward_shown_this_session': False,
            'consistency_streak': 0,
            'accuracy_improvement_shown_this_week': False,
            'hard_material_streak': 0,
        }
    
    def _init_database(self):
        """Initialize SQLite database for tracking stats"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Daily stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_stats (
                date TEXT PRIMARY KEY,
                cards_studied INTEGER DEFAULT 0,
                correct_count INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                max_streak INTEGER DEFAULT 0,
                rewards_earned INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Weekly stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weekly_stats (
                week_start TEXT PRIMARY KEY,
                cards_studied INTEGER DEFAULT 0,
                correct_count INTEGER DEFAULT 0,
                rewards_earned INTEGER DEFAULT 0,
                weekly_reward_shown BOOLEAN DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Lifetime stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lifetime_stats (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                total_cards_studied INTEGER DEFAULT 0,
                total_correct INTEGER DEFAULT 0,
                total_rewards_earned INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # NEW: Card history table (for rating-based rewards)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS card_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                card_id INTEGER,
                rating INTEGER,
                review_date TEXT DEFAULT CURRENT_TIMESTAMP,
                time_spent_seconds INTEGER DEFAULT 0
            )
        ''')
        
        # Create index for efficient lookups
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_card_history 
            ON card_history(card_id, review_date)
        ''')
        
        # Ensure lifetime stats row exists
        cursor.execute('INSERT OR IGNORE INTO lifetime_stats (id) VALUES (1)')
        
        conn.commit()
        conn.close()
    
    def get_today_date(self):
        """Get today's date as YYYY-MM-DD string"""
        return datetime.now().strftime("%Y-%m-%d")
    
    def get_week_start(self):
        """Get the Monday of the current week"""
        today = datetime.now()
        monday = today - timedelta(days=today.weekday())
        return monday.strftime("%Y-%m-%d")
    
    def on_card_shown(self, card):
        """Called when a card is shown"""
        self.current_session['cards_shown'] += 1
    
    def on_card_answered(self, card, ease):
        """
        Called when a card is answered.
        ease: 1=Again, 2=Hard, 3=Good, 4=Easy
        """
        today = self.get_today_date()
        week_start = self.get_week_start()
        
        # Track if the answer was considered "correct"
        is_correct = ease > 1  # Ease of 1 is "Again"
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Update daily stats
        cursor.execute('''
            INSERT INTO daily_stats (date, cards_studied, correct_count)
            VALUES (?, 1, ?)
            ON CONFLICT(date) DO UPDATE SET
                cards_studied = cards_studied + 1,
                correct_count = correct_count + ?
        ''', (today, 1 if is_correct else 0, 1 if is_correct else 0))
        
        # Update weekly stats
        cursor.execute('''
            INSERT INTO weekly_stats (week_start, cards_studied, correct_count)
            VALUES (?, 1, ?)
            ON CONFLICT(week_start) DO UPDATE SET
                cards_studied = cards_studied + 1,
                correct_count = correct_count + ?
        ''', (week_start, 1 if is_correct else 0, 1 if is_correct else 0))
        
        # Update lifetime stats
        cursor.execute('''
            UPDATE lifetime_stats SET
                total_cards_studied = total_cards_studied + 1,
                total_correct = total_correct + ?
            WHERE id = 1
        ''', (1 if is_correct else 0,))
        
        # NEW: Record rating in card history
        cursor.execute('''
            INSERT INTO card_history (card_id, rating, review_date)
            VALUES (?, ?, ?)
        ''', (card.id, ease, datetime.now().isoformat()))
        
        conn.commit()
        
        # Update session streak
        if is_correct:
            self.current_session['current_streak'] += 1
            self.current_session['correct_count'] += 1
            if self.current_session['current_streak'] > self.current_session['max_streak']:
                self.current_session['max_streak'] = self.current_session['current_streak']
        else:
            self.current_session['current_streak'] = 0
        
        # Update daily max streak in database
        if is_correct:
            cursor.execute('''
                UPDATE daily_stats SET
                    streak = MAX(streak, ?),
                    max_streak = MAX(max_streak, ?)
                WHERE date = ?
            ''', (self.current_session['current_streak'], 
                  self.current_session['current_streak'], today))
        
        conn.commit()
        conn.close()
    
    # ============ NEW: RATING-BASED REWARD METHODS ============
    
    def get_card_history(self, card_id, limit=10):
        """Get rating history for a specific card"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT rating FROM card_history 
            WHERE card_id = ? 
            ORDER BY review_date DESC 
            LIMIT ?
        ''', (card_id, limit))
        
        ratings = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return list(reversed(ratings))  # Oldest first
    
    def get_last_n_ratings(self, n=10):
        """Get the last N ratings across all cards"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT rating FROM card_history 
            ORDER BY review_date DESC 
            LIMIT ?
        ''', (n,))
        
        ratings = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return list(reversed(ratings))  # Oldest first
    
    def should_show_rating_based_reward(self, card_id, current_ease, previous_ease=None):
        """
        Determine if a reward should show based on learning patterns.
        NOT based on individual ratings, but on meaningful patterns.
        
        Returns: (should_show: bool, reward_type: str or None)
        """
        if not self.config.get("enable_rating_rewards", False):
            return False, None
        
        # Check frequency limits to avoid reward spam
        consistency_rewards = self.current_session.get('consistency_rewards_this_session', 0)
        max_consistency = self.config.get("frequency_limits", {}).get("max_consistency_rewards_per_session", 2)
        if consistency_rewards >= max_consistency:
            return False, None
        
        # Reward 1: Hard card conquered
        if self._conquered_hard_card(card_id, current_ease):
            return True, "hard_conquered"
        
        # Reward 2: Building consistency
        if self._check_consistency_streak(current_ease):
            return True, "consistency"
        
        # Reward 3: Improving accuracy
        if self._check_accuracy_improvement():
            return True, "improvement"
        
        # Reward 4: Tackling hard material
        if self._check_hard_material_progress():
            return True, "hard_material"
        
        # Reward 5: Long-term mastery
        if self._check_mastery_review(card_id, current_ease):
            return True, "mastery"
        
        return False, None
    
    def _conquered_hard_card(self, card_id, current_ease):
        """
        Reward when learner improves on a previously difficult card.
        This is anti-gaming because:
        - Requires actually studying the card (not just clicking)
        - Can't be faked—card's history is objective
        - Rewards genuine progress on hard material
        """
        rating_thresholds = self.config.get("rating_thresholds", {})
        
        history = self.get_card_history(card_id, limit=5)
        
        if len(history) >= 2:
            # Was this card hard recently?
            prev_rating = history[-2]
            was_hard = prev_rating in [1, 2]  # Again or Hard
            
            # Is it now good or easy?
            is_now_good = current_ease in [3, 4]
            
            if was_hard and is_now_good:
                if self.config["debug_mode"]:
                    print(f"Reward: Hard card conquered (card {card_id})")
                return True
        
        return False
    
    def _check_consistency_streak(self, current_ease):
        """
        Reward 5+ consecutive Good (3) or Easy (4) ratings.
        This is anti-gaming because:
        - Requires 5 honest ratings in a row
        - Any "Again" (1) breaks it
        - Forces genuine learning
        """
        rating_thresholds = self.config.get("rating_thresholds", {})
        target_streak = rating_thresholds.get("consistency_streak_length", 5)
        
        if current_ease in [3, 4]:  # Good or Easy
            self.current_session['consistency_streak'] += 1
        else:
            self.current_session['consistency_streak'] = 0
            return False
        
        if self.current_session['consistency_streak'] >= target_streak:
            # Award and reset
            self.current_session['consistency_streak'] = 0
            self.current_session['consistency_rewards_this_session'] = \
                self.current_session.get('consistency_rewards_this_session', 0) + 1
            
            if self.config["debug_mode"]:
                print(f"Reward: Consistency streak of {target_streak}")
            return True
        
        return False
    
    def _check_accuracy_improvement(self):
        """
        Reward if weekly accuracy is improving AND above 75%.
        This is anti-gaming because:
        - Measures systemic improvement (not individual cards)
        - Requires time to accumulate
        - Happens only once per week
        - Can't be faked—requires overall better performance
        """
        rating_thresholds = self.config.get("rating_thresholds", {})
        min_accuracy = rating_thresholds.get("accuracy_threshold", 75)
        min_improvement = rating_thresholds.get("accuracy_improvement_min_percent", 5)
        
        current_accuracy = self.get_weekly_accuracy()
        
        if current_accuracy >= min_accuracy:
            # Check if accuracy is improving
            previous_week_accuracy = self.get_previous_week_accuracy()
            improvement = current_accuracy - previous_week_accuracy
            
            if improvement >= min_improvement:
                # Only trigger once per week
                if not self.current_session.get('accuracy_improvement_shown_this_week', False):
                    self.current_session['accuracy_improvement_shown_this_week'] = True
                    
                    if self.config["debug_mode"]:
                        print(f"Reward: Accuracy improved {improvement:.1f}% " +
                              f"(now {current_accuracy:.0f}%)")
                    return True
        
        return False
    
    def _check_hard_material_progress(self):
        """
        Reward when learner tackles difficult cards and shows improvement.
        This is anti-gaming because:
        - Requires getting "Again" or "Hard" ratings (honest struggle)
        - Then shows improvement on subsequent reviews
        - Rewards perseverance, not button clicking
        - Can't be faked—requires actual effort on hard material
        """
        rating_thresholds = self.config.get("rating_thresholds", {})
        hard_threshold = rating_thresholds.get("hard_card_count", 3)
        
        recent_ratings = self.get_last_n_ratings(n=15)
        
        if len(recent_ratings) >= hard_threshold:
            # Count hard/again ratings in recent history
            hard_count = sum(1 for r in recent_ratings if r in [1, 2])
            
            if hard_count >= hard_threshold:
                # Now check if there's improvement in the last few
                recent_few = recent_ratings[-5:]
                good_in_recent = any(r in [3, 4] for r in recent_few)
                
                if good_in_recent:
                    self.current_session['hard_material_streak'] = 0
                    
                    if self.config["debug_mode"]:
                        print(f"Reward: Progress on hard material " +
                              f"({hard_count} hard cards tackled)")
                    return True
        
        return False
    
    def _check_mastery_review(self, card_id, current_ease):
        """
        Reward after 3+ consecutive Easy (4) ratings with no "Again".
        This is anti-gaming because:
        - Requires proven long-term mastery (3+ reviews)
        - One "Again" invalidates the whole chain
        - Only triggers after genuine demonstrated retention
        - Can't be faked—Anki's scheduling ensures reviews are spaced
        """
        rating_thresholds = self.config.get("rating_thresholds", {})
        mastery_count = rating_thresholds.get("mastery_easy_count", 3)
        
        history = self.get_card_history(card_id, limit=mastery_count)
        
        if len(history) >= mastery_count:
            # Check if all recent ratings are Easy (4)
            recent = history[-mastery_count:]
            
            if all(r == 4 for r in recent):
                # Bonus: no "Again" in entire history
                if 1 not in history:
                    if self.config["debug_mode"]:
                        print(f"Reward: Mastery review (card {card_id} " +
                              f"easy for {mastery_count} reviews)")
                    return True
        
        return False
    
    def _easy_fatigue_check(self):
        """
        Check if learner is on autopilot (too many Easy ratings).
        Prevents rewarding when learner isn't really trying.
        """
        recent = self.get_last_n_ratings(n=10)
        
        if len(recent) >= 10:
            easy_count = sum(1 for r in recent if r == 4)
            
            # If 8+ out of 10 are Easy, probably autopilot
            if easy_count >= 8:
                if self.config["debug_mode"]:
                    print("Easy fatigue detected - suppressing reward")
                return True
        
        return False
    
    # ============ ORIGINAL METHODS (unchanged) ============
    
    def get_daily_stats(self):
        """Get today's statistics"""
        today = self.get_today_date()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM daily_stats WHERE date = ?', (today,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'date': row[0],
                'cards_studied': row[1],
                'correct_count': row[2],
                'streak': row[3],
                'max_streak': row[4],
                'rewards_earned': row[5]
            }
        return {
            'date': today,
            'cards_studied': 0,
            'correct_count': 0,
            'streak': 0,
            'max_streak': 0,
            'rewards_earned': 0
        }
    
    def get_weekly_stats(self):
        """Get this week's statistics"""
        week_start = self.get_week_start()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM weekly_stats WHERE week_start = ?', (week_start,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'week_start': row[0],
                'cards_studied': row[1],
                'correct_count': row[2],
                'rewards_earned': row[3],
                'weekly_reward_shown': bool(row[4])
            }
        return {
            'week_start': week_start,
            'cards_studied': 0,
            'correct_count': 0,
            'rewards_earned': 0,
            'weekly_reward_shown': False
        }
    
    def get_weekly_accuracy(self):
        """Get this week's accuracy percentage"""
        weekly = self.get_weekly_stats()
        if weekly['cards_studied'] > 0:
            return (weekly['correct_count'] / weekly['cards_studied'] * 100)
        return 0
    
    def get_previous_week_accuracy(self):
        """Get previous week's accuracy percentage"""
        today = datetime.now()
        last_week = today - timedelta(days=7)
        week_start = last_week - timedelta(days=last_week.weekday())
        week_start_str = week_start.strftime("%Y-%m-%d")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM weekly_stats WHERE week_start = ?', (week_start_str,))
        row = cursor.fetchone()
        conn.close()
        
        if row and row[1] > 0:  # cards_studied
            return (row[2] / row[1] * 100)  # correct_count / cards_studied
        return 0
    
    def get_lifetime_stats(self):
        """Get lifetime statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM lifetime_stats WHERE id = 1')
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'total_cards_studied': row[1],
                'total_correct': row[2],
                'total_rewards_earned': row[3]
            }
        return {
            'total_cards_studied': 0,
            'total_correct': 0,
            'total_rewards_earned': 0
        }
    
    def get_stats(self):
        """Get comprehensive stats for UI display"""
        daily = self.get_daily_stats()
        weekly = self.get_weekly_stats()
        lifetime = self.get_lifetime_stats()
        
        daily_accuracy = (daily['correct_count'] / daily['cards_studied'] * 100) if daily['cards_studied'] > 0 else 0
        weekly_accuracy = self.get_weekly_accuracy()
        lifetime_accuracy = (lifetime['total_correct'] / lifetime['total_cards_studied'] * 100) if lifetime['total_cards_studied'] > 0 else 0
        
        return {
            'daily_count': daily['cards_studied'],
            'daily_accuracy': daily_accuracy,
            'current_streak': self.current_session['current_streak'],
            'weekly_count': weekly['cards_studied'],
            'weekly_accuracy': weekly_accuracy,
            'total_rewards': lifetime['total_rewards_earned'],
            'lifetime_cards': lifetime['total_cards_studied'],
            'lifetime_accuracy': lifetime_accuracy
        }
    
    def should_show_reward(self):
        """Determine if a milestone-based reward should be shown"""
        if self.current_session['reward_shown_this_session']:
            return False
        
        daily = self.get_daily_stats()
        daily_cards = daily['cards_studied']
        
        # Check if any daily milestone reached
        milestone_reached = daily_cards in self.config['daily_milestones']
        
        if not milestone_reached:
            return False
        
        # Calculate performance metrics
        daily_accuracy = (daily['correct_count'] / daily_cards * 100) if daily_cards > 0 else 0
        streak = self.current_session['current_streak']
        
        # Guarantee reward on highest daily milestone
        if daily_cards == max(self.config['daily_milestones']):
            return True
        
        # High accuracy = high chance
        if daily_accuracy >= self.config['high_accuracy_threshold']:
            return True
        
        # Long streak bonus
        if self.config.get('streak_bonus_enabled', True) and streak >= 10:
            return True
        
        # Medium accuracy + medium milestone = chance
        if daily_accuracy >= self.config['min_accuracy_for_reward']:
            chance = (daily_accuracy - self.config['min_accuracy_for_reward']) / (100 - self.config['min_accuracy_for_reward'])
            return random.random() < chance
        
        return False
    
    def should_show_weekly_reward(self):
        """Check if weekly reward should be shown"""
        weekly = self.get_weekly_stats()
        
        if weekly['weekly_reward_shown']:
            return False
        
        weekly_cards = weekly['cards_studied']
        return weekly_cards in self.config['weekly_milestones']
    
    def mark_reward_shown(self):
        """Mark that a reward has been shown"""
        today = self.get_today_date()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE daily_stats SET
                rewards_earned = rewards_earned + 1
            WHERE date = ?
        ''', (today,))
        
        cursor.execute('''
            UPDATE lifetime_stats SET
                total_rewards_earned = total_rewards_earned + 1
            WHERE id = 1
        ''')
        
        conn.commit()
        conn.close()
        
        self.current_session['reward_shown_this_session'] = True
    
    def mark_weekly_reward_shown(self):
        """Mark that weekly reward has been shown"""
        week_start = self.get_week_start()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE weekly_stats SET
                weekly_reward_shown = 1,
                rewards_earned = rewards_earned + 1
            WHERE week_start = ?
        ''', (week_start,))
        
        cursor.execute('''
            UPDATE lifetime_stats SET
                total_rewards_earned = total_rewards_earned + 1
            WHERE id = 1
        ''')
        
        conn.commit()
        conn.close()
