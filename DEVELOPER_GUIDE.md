# Implementation Notes & Developer Guide 👨‍💻

## Architecture Overview

The Fun Rewards add-on is built with these key components:

### 1. **__init__.py** - Main Entry Point
- Loads configuration
- Initializes tracker and trivia manager
- Registers Anki hooks (events)
- Sets up UI menu actions

### 2. **reward_tracker.py** - Core Logic
- Tracks daily/weekly milestones
- Calculates performance metrics
- Manages statistics database
- Determines reward eligibility

### 3. **trivia_manager.py** - Content Management
- Manages trivia question database
- Loads/saves questions from JSON
- Creates reward deck
- Handles card creation

### 4. **ui_components.py** - User Interface
- Displays reward dialogs
- Shows trivia cards with answers
- Stats widget for sidebar
- Celebration animations

## Key Algorithms

### Milestone Detection
```
IF cards_studied reaches [10, 25, 50, etc.]:
    Check if reward should be shown
    Add reward to review queue
```

### Performance-Based Reward Logic
```
CALCULATE:
  - accuracy = correct_answers / total_cards
  - streak = consecutive_correct_answers
  - session_time = current_session_duration

IF accuracy >= 90%:
    SHOW reward (high probability)
ELSE IF accuracy >= 75% AND streak >= 5:
    SHOW reward (medium probability)
ELSE IF daily_milestone == max_milestone:
    SHOW reward (guaranteed)
ELSE:
    DON'T show reward
```

### Data Persistence

**SQLite Database** (`stats.db`):
- **daily_stats**: Daily progress by date
- **weekly_stats**: Weekly progress by week
- **lifetime_stats**: Total cumulative stats

**JSON Configuration** (`config.json`):
- Milestones and thresholds
- UI settings and preferences
- Debug flags

**JSON Trivia** (`trivia_questions.json`):
- Organized by category
- Includes question and answer
- Rich HTML formatting support

## Hook System

The add-on uses Anki's GUI hook system:

```python
# Called when card is about to be shown
gui_hooks.card_will_show.append(on_card_will_show)

# Called after card is answered
gui_hooks.reviewer_did_answer_card.append(on_card_answer)

# Called when reviewer opens
gui_hooks.reviewer_did_show_question.append(on_reviewer_show)
```

## Performance Considerations

1. **Database Queries**
   - Minimized with efficient SQL
   - Only called on answer, not during display
   - Connection pooling to reduce overhead

2. **Trivia Loading**
   - Loaded once on startup
   - Cached in memory
   - Shuffled to prevent repetition

3. **UI Responsiveness**
   - Dialogs are modal to prevent multiple opens
   - Stats calculated on-demand
   - Minimal impact on review speed

## Error Handling

The add-on includes try-catch blocks for:
- JSON file loading errors
- Database access issues
- Anki API failures
- Configuration parsing errors

**Debug Mode**: Set `debug_mode: true` to see detailed error messages.

## Future Enhancement Ideas

### Phase 2 Features
1. **Custom Reward Decks**
   - Let users import their own trivia
   - Support for different categories per subject

2. **Advanced Analytics**
   - Charts of accuracy trends
   - Prediction of reward frequency
   - Study time analysis

3. **Gamification**
   - Achievement badges
   - Leaderboard (local)
   - Streak notifications

4. **Accessibility**
   - Dark mode support
   - Font size adjustment
   - High contrast option

5. **Integration**
   - Sync statistics across devices
   - Export progress reports
   - Share achievements

### Phase 3 Ideas
- AI-generated trivia based on study material
- Adaptive difficulty based on age/level
- Social features for group study
- Voice-based trivia options

## Testing Checklist

### Unit Tests
- [ ] Milestone detection accurate
- [ ] Performance calculation correct
- [ ] Database operations work
- [ ] Trivia loading functions

### Integration Tests
- [ ] Hooks fire at correct times
- [ ] UI displays properly
- [ ] Configuration loads correctly
- [ ] Stats persist across sessions

### User Acceptance Tests
- [ ] First reward appears at 10 cards
- [ ] Rewards increase with accuracy
- [ ] Dialog closes properly
- [ ] No impact on card scheduling

### Edge Cases
- [ ] Behavior with 0% accuracy
- [ ] Behavior with 100% accuracy
- [ ] Week boundary handling
- [ ] Midnight reset timing
- [ ] Missing configuration file
- [ ] Corrupted database recovery

## Configuration Best Practices

### For Beginners
```json
{
  "daily_milestones": [5, 15, 30],
  "min_accuracy_for_reward": 70,
  "high_accuracy_threshold": 85
}
```
(More frequent rewards for motivation)

### For Intermediate
```json
{
  "daily_milestones": [10, 25, 50],
  "min_accuracy_for_reward": 75,
  "high_accuracy_threshold": 90
}
```
(Default balanced approach)

### For Advanced
```json
{
  "daily_milestones": [25, 50, 100],
  "min_accuracy_for_reward": 85,
  "high_accuracy_threshold": 95
}
```
(Fewer but more meaningful rewards)

## Trivia Question Guidelines

### Length
- Question: 5-15 words max
- Answer: 1-3 sentences max
- Fun fact: 1-2 sentences max

### Tone
- Enthusiastic and friendly
- Age-appropriate (tweens: 8-14)
- Encouraging and celebratory
- No complex jargon

### Format
```json
{
  "question": "Opening emoji + Question text? Closing emoji",
  "answer": "Direct answer!<br><br><em>Fun fact or context.</em>"
}
```

### Quality Checklist
- [ ] Age-appropriate
- [ ] Grammatically correct
- [ ] Engaging and interesting
- [ ] Accurate information
- [ ] Clear answer
- [ ] Good emojis used

## Debugging

### Enable Debug Mode
In `config.json`:
```json
{
  "debug_mode": true
}
```

### Check Logs
Look for printed messages in:
- Anki's add-ons console (Tools → Add-ons → View Files)
- System terminal where Anki was launched

### Common Debug Messages
```
Fun Rewards Add-on loaded successfully
Config: {...}
Addon path: /path/to/addon

On milestone: 10 cards today
Performance: 85% accuracy, 5 streak
Showing reward...
Reward closed, resuming study
```

## Database Schema

### daily_stats
```sql
CREATE TABLE daily_stats (
    date TEXT PRIMARY KEY,
    cards_studied INTEGER,
    correct_count INTEGER,
    streak INTEGER,
    max_streak INTEGER,
    rewards_earned INTEGER,
    last_updated TIMESTAMP
)
```

### weekly_stats
```sql
CREATE TABLE weekly_stats (
    week_start TEXT PRIMARY KEY,
    cards_studied INTEGER,
    correct_count INTEGER,
    rewards_earned INTEGER,
    weekly_reward_shown BOOLEAN,
    last_updated TIMESTAMP
)
```

### lifetime_stats
```sql
CREATE TABLE lifetime_stats (
    id INTEGER PRIMARY KEY,
    total_cards_studied INTEGER,
    total_correct INTEGER,
    total_rewards_earned INTEGER,
    last_updated TIMESTAMP
)
```

## API Reference for Developers

### RewardTracker Class

```python
# Initialize
tracker = RewardTracker(collection, config)

# Methods
tracker.on_card_shown(card)           # Called when card shown
tracker.on_card_answered(card, is_correct)  # Called when answered
tracker.should_show_reward()          # Returns: bool
tracker.should_show_weekly_reward()   # Returns: bool
tracker.get_stats()                   # Returns: dict
tracker.get_daily_stats()             # Returns: dict
tracker.get_weekly_stats()            # Returns: dict
tracker.get_lifetime_stats()          # Returns: dict
tracker.mark_reward_shown()           # Updates database
```

### TriviaManager Class

```python
# Initialize
manager = TriviaManager(trivia_path, collection, config)

# Methods
manager.get_reward_card()             # Returns: dict
manager.add_reward_card_to_deck(q)   # Adds to Anki
manager._load_trivia()                # Loads from JSON
manager._ensure_reward_deck()         # Creates deck if needed
```

## Version History

### v1.0 (Initial Release)
- Daily & weekly milestones
- Performance-based rewards
- 40+ trivia questions
- Statistics tracking
- Full customization

## License & Attribution

Created for educational purposes. All code is free to modify and distribute.

---

**Happy coding! Questions? Check the README.md or add an issue tracker.** 🚀
