# Rating-Based Rewards Strategy: Preventing Gaming 🎯

## The Problem

Anki tracks four ratings:
- **Again** (1): Card was too hard, reschedule immediately
- **Hard** (2): Correct but difficult, longer review interval
- **Good** (3): Correct, normal review interval  
- **Easy** (4): Correct and easy, long review interval

**The Gaming Risk**: If you reward "Easy" ratings, learners might:
- Click "Easy" on everything to earn rewards
- Skip difficult cards to maintain high "Easy" rate
- Damage their learning process
- Undermine Anki's spaced repetition algorithm

---

## Solution: Reward *Effort & Consistency*, Not Button Presses

### Core Principle
**Reward what's hard, not what's easy.**

Instead of rewarding the rating itself, reward the *patterns behind the ratings* that indicate genuine learning:

---

## Recommended Reward Triggers (By Rating Pattern)

### 1. **The "Hard Card Conquered" Reward** ⚔️
**Trigger**: User rates a card "Good" or "Easy" after previously rating it "Again" or "Hard"

```python
IF (previous_rating in ["Again", "Hard"] AND 
    current_rating in ["Good", "Easy"]):
    SHOW reward (shows progress on difficult material)
    
POINTS: +2 (progress on challenging content)
```

**Why it works**:
- Rewards actual learning, not clicking
- User can't game this—they have to study the hard cards
- Encourages tackling difficult material
- Genuine sign of spaced repetition working

### 2. **The "Consistency" Reward** 📈
**Trigger**: 5+ consecutive "Good" or "Easy" ratings

```python
IF (consecutive_good_or_easy_count >= 5):
    SHOW reward (shows mastery building)
    reset counter
    
POINTS: +1 (consistency reward)
```

**Why it works**:
- "Good" is the healthiest rating (shows normal retention)
- Hard to maintain accidentally
- Indicates genuine mastery, not guessing
- Resets on "Again" to stay honest

### 3. **The "Improving Accuracy" Reward** 📊
**Trigger**: Accuracy trend improving (measured by Good+Easy vs Again+Hard ratio)

```python
IF (this_week_accuracy > last_week_accuracy AND accuracy >= 75%):
    SHOW reward
    
CALCULATION:
  accuracy = (good_count + easy_count) / total_cards * 100
```

**Why it works**:
- Measures overall learning trend
- Can't be gamed by individual cards
- Encourages steady improvement
- Neutral to the Anki algorithm

### 4. **The "Hard Card Study Streak" Reward** 💪
**Trigger**: User gets 3+ "Hard" or "Again" ratings, then improves

```python
IF (recent_hard_count >= 3 AND 
    last_3_ratings contains at least 1 "Good"):
    SHOW reward (shows resilience)
    
POINTS: +2 (tackling difficult material)
```

**Why it works**:
- Rewards willingness to struggle
- Shows learner didn't give up
- Encourages perseverance
- Can't be gamed (requires actual effort)

### 5. **The "Mastery Review" Reward** 🏆
**Trigger**: Review card that's been "Easy" for 3+ reviews without an "Again"

```python
IF (card_rating_history == ["Easy", "Easy", "Easy"] AND 
    no_again_in_history):
    SHOW reward (long-term retention)
    
POINTS: +3 (genuine mastery)
```

**Why it works**:
- Only triggers after long-term success
- Rewards genuine retention, not short-term performance
- Can't be gamed—needs sustained mastery
- Validates the spaced repetition system

---

## What NOT to Reward

### ❌ Direct Rating Rewards
```python
# DON'T do this:
IF rating == "Easy":
    SHOW reward  # ← Gaming magnet!
```

### ❌ "Easy" Count Milestones
```python
# DON'T do this:
IF easy_count_today >= 10:
    SHOW reward  # ← Encourages button mashing
```

### ❌ "Good" Streaks Longer Than 5
```python
# DON'T do this:
IF consecutive_good >= 15:
    SHOW reward  # ← Might encourage "Easy" guesses
```

### ❌ Perfect Days (All "Good" or "Easy")
```python
# DON'T do this:
IF all_ratings_today == "Good":
    SHOW reward  # ← Penalizes learners who tackle hard cards
```

---

## Implementation: Updated Reward Tracker

### New Method: `should_show_rating_based_reward()`

```python
def should_show_rating_based_reward(self, card_id, current_rating, previous_rating):
    """
    Determine if a reward should show based on ratings pattern.
    NOT based on the rating itself, but on learning patterns.
    """
    
    # Reward 1: Hard card conquered
    if self._conquered_hard_card(card_id, current_rating, previous_rating):
        return True, "hard_conquered"
    
    # Reward 2: Building consistency
    if self._check_consistency_streak(current_rating):
        return True, "consistency"
    
    # Reward 3: Improving accuracy
    if self._check_accuracy_improvement():
        return True, "improvement"
    
    # Reward 4: Tackling hard material
    if self._check_hard_material_progress():
        return True, "hard_material"
    
    # Reward 5: Long-term mastery
    if self._check_mastery_review(card_id, current_rating):
        return True, "mastery"
    
    return False, None

def _conquered_hard_card(self, card_id, current, previous):
    """Reward when learner improves on a difficult card."""
    # Get card history from database
    history = self.get_card_history(card_id)
    
    # Was this card hard recently?
    if len(history) >= 2:
        prev_rating = history[-2]
        if prev_rating in [1, 2]:  # Again or Hard
            if current in [3, 4]:  # Good or Easy
                return True
    return False

def _check_consistency_streak(self, current_rating):
    """Reward 5+ consecutive Good or Easy ratings."""
    if current_rating not in [3, 4]:
        self.consistency_streak = 0
        return False
    
    self.consistency_streak += 1
    
    if self.consistency_streak >= 5:
        self.consistency_streak = 0
        return True
    
    return False

def _check_accuracy_improvement(self):
    """Reward if accuracy is improving AND above 75%."""
    current = self.get_weekly_accuracy()
    previous = self.get_previous_week_accuracy()
    
    if current > previous and current >= 75:
        # Only trigger once per week
        if not self.accuracy_improvement_shown_this_week:
            self.accuracy_improvement_shown_this_week = True
            return True
    
    return False

def _check_hard_material_progress(self):
    """Reward when learner tackles difficult cards."""
    recent_ratings = self.get_last_10_ratings()
    
    hard_count = sum(1 for r in recent_ratings if r in [1, 2])
    
    if hard_count >= 3:
        good_in_recent = any(r in [3, 4] for r in recent_ratings[-5:])
        
        if good_in_recent:
            self.hard_material_streak = 0
            return True
    
    return False

def _check_mastery_review(self, card_id, current_rating):
    """Reward after 3+ consecutive Easy ratings (long-term mastery)."""
    history = self.get_card_history(card_id)
    
    if len(history) >= 3:
        last_3 = history[-3:]
        
        # All Easy, no Again
        if all(r == 4 for r in last_3):
            return True
    
    return False
```

---

## Configuration for Rating-Based Rewards

Add to `config.json`:

```json
{
  "enable_rating_rewards": true,
  "rating_reward_types": {
    "hard_conquered": true,
    "consistency_streak": true,
    "accuracy_improvement": true,
    "hard_material": true,
    "mastery_review": true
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
    "accuracy_improvement_once_per_week": true
  }
}
```

---

## Updated Hook: on_card_answer()

```python
def on_card_answer(card, ease):
    """
    Called when user rates a card.
    ease: 1=Again, 2=Hard, 3=Good, 4=Easy
    """
    if not config["enable_rewards"]:
        return
    
    # Get previous rating for this card
    previous_rating = reward_tracker.get_previous_rating(card.id)
    
    # Check rating-based reward conditions
    should_reward, reward_type = reward_tracker.should_show_rating_based_reward(
        card.id,
        ease,
        previous_rating
    )
    
    # Also check for card-count milestones (original logic)
    reward_tracker.on_card_answered(card, ease)
    
    if should_reward:
        reward_card = trivia_manager.get_reward_card()
        if reward_card:
            show_reward_card(mw, reward_card)
            reward_tracker.mark_reward_shown()
            
            # Track which reward type was shown
            if config["debug_mode"]:
                print(f"Reward shown: {reward_type}")
```

---

## Database Changes: Track Rating History

### New Table: card_history

```sql
CREATE TABLE card_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id INTEGER,
    rating INTEGER,
    review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    time_spent_seconds INTEGER,
    FOREIGN KEY(card_id) REFERENCES cards(id)
)

CREATE INDEX idx_card_history ON card_history(card_id, review_date)
```

This lets us look back at a card's rating history to detect patterns like "previously hard, now good."

---

## The Psychology: Why This Works

### ✅ Authentic Learning Signals
- Rewards actual knowledge retention
- Aligns with Anki's spaced repetition goals
- Measures what matters: *understanding*, not *buttons*

### ✅ Anti-Gaming Design
- Can't be gamed without actually learning
- "Hard card conquered" requires studying hard cards
- "Consistency" is hard to fake
- "Accuracy improvement" takes time

### ✅ Motivates Right Behaviors
- Encourages tackling difficult material
- Rewards persistence through struggle
- Celebrates long-term mastery
- Builds sustainable learning habits

### ✅ Protects the Algorithm
- Doesn't incentivize mis-rating
- Neutral to Anki's scheduling
- Respects spaced repetition science
- Doesn't penalize learners who find material easy

---

## Example Scenario: Honest Learning

**Day 1**
- Studies difficult card, rates it "Hard" (2)
- Studies 8 other cards, gets 7 "Good" (3) and 1 "Again" (1)

**Day 2**
- Reviews difficult card again, rates it "Good" (3) ← Progress! 🎉
- **REWARD SHOWN**: "Hard Card Conquered"
- Continues studying
- Gets 5 "Good" in a row ← Consistency building
- **REWARD SHOWN**: "Consistency Streak"

**Week 2**
- Maintains 82% accuracy (up from 77%) ← Improving! 🎉
- **REWARD SHOWN**: "Accuracy Improvement"
- Keeps at it

**Month 1**
- A card that's been "Easy" (4) for 3 reviews straight
- **REWARD SHOWN**: "Mastery Review"

✅ **Learner is rewarded for learning, not gaming.**

---

## Example Scenario: Gaming Attempt

**Day 1 (Gaming attempt)**
- Studies card, doesn't really know it
- Clicks "Easy" (4) anyway to try gaming the system
- No reward shown ✓ (only ratings, not individual easymarks)

**Day 2**
- Card comes back in review
- Learner doesn't remember it
- Has to click "Again" (1) ✗
- Anki algorithm re-schedules it
- Learner's true knowledge exposed

**Result**: Gaming backfires
- System detects struggle on "easy" cards
- Accuracy drops
- No rewards until genuine improvement
- Learner learns that honesty is the best policy

---

## Advanced: Contextual Rewards

### Avoid "Easy" Fatigue
If a learner gets too many "Easy" ratings in a row (meaning material is too easy), don't reward:

```python
def _easy_fatigue_check(self):
    """Avoid rewarding if learner is on autopilot."""
    recent = self.get_last_10_ratings()
    easy_count = sum(1 for r in recent if r == 4)
    
    if easy_count >= 8:  # All easy = probably autopilot
        return True  # Fatigue detected, don't reward
    
    return False
```

### Reward "Again" Recovery
Actually, reward when someone gets "Again" but shows they'll persevere:

```python
def _recovery_from_failure(self):
    """Reward resilience after getting 'Again'."""
    recent = self.get_last_5_ratings()
    
    if recent[0] == 1:  # Just got "Again"
        # Don't reward yet...
        pass
    elif recent[0] in [3, 4] and recent[1] == 1:
        # Got Again, then improved to Good/Easy
        # That's resilience! Reward it
        return True
    
    return False
```

---

## Summary: The Anti-Gaming Framework

| Reward Type | Trigger | Can Be Gamed? | Why/Why Not |
|------------|---------|-------------|-----------|
| Hard Card Conquered | Previous Hard → Current Good | ❌ No | Requires actual study |
| Consistency Streak | 5+ Good/Easy in a row | ⚠️ Hard | Would need sustained honesty |
| Accuracy Improvement | Weekly accuracy trend up | ❌ No | Takes time, systemic |
| Hard Material Progress | 3+ Hard/Again, then Good | ❌ No | Requires studying difficult cards |
| Mastery Review | 3+ Easy in a row, no Again | ✅ Maybe | But only after proven mastery |

**Bottom line**: Reward learning patterns, not button presses. Make gaming harder than genuine studying.

---

## Next Steps

1. **Update `reward_tracker.py`** with the new methods
2. **Update database** with `card_history` table
3. **Update `config.json`** with rating reward settings
4. **Update `__init__.py`** hook to pass ease rating
5. **Test thoroughly** to ensure no gaming incentives

Would you like me to provide the updated code for `reward_tracker.py` with these methods implemented?
