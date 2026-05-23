# Fun Rewards Anki Add-on 🎁

A motivating Anki add-on that displays tween-appropriate trivia reward cards based on daily and weekly study milestones. Rewards appear when learners make good progress, with frequency varying based on their performance.

## Features ✨

- **Milestone-Based Rewards**: Triggers rewards when you hit daily (10, 25, 50 cards) and weekly (50, 150, 300 cards) study targets
- **Performance-Adaptive**: Rewards appear more frequently based on your accuracy and study streaks
- **Tween-Appropriate Content**: Fun trivia questions covering science, animals, space, history, human body, and technology
- **Progress Tracking**: Built-in stats dashboard showing daily accuracy, streaks, and lifetime rewards
- **Customizable**: Easily adjust milestones, accuracy thresholds, and reward frequency
- **No Impact on Grades**: Reward cards don't affect your Anki statistics or card scheduling

## Installation

### Prerequisites
- Anki 2.1.50 or later

### Steps

1. **Download the Add-on**
   - Download this folder as `fun_rewards.zip`

2. **Install in Anki**
   - Open Anki
   - Go to **Tools → Add-ons → Install Add-on**
   - Select the `fun_rewards.zip` file
   - Restart Anki

3. **Verify Installation**
   - Check **Tools → Fun Rewards Stats** to see your statistics
   - The add-on is ready to use!

## How It Works 🎮

### Daily Milestones
- Study 10 cards → Possible reward
- Study 25 cards → Possible reward
- Study 50 cards → Likely reward

### Weekly Milestones
- Study 50 cards/week → Possible reward
- Study 150 cards/week → Possible reward
- Study 300 cards/week → Special weekly reward

### Performance Affects Rewards
The add-on calculates your:
- **Accuracy**: Correct answers / Total cards
- **Streak**: Consecutive correct answers
- **Session Duration**: How long you've been studying

Higher performance = more reward opportunities!

### Reward Display
When you earn a reward:
1. A celebration dialog appears
2. Shows a fun trivia question
3. Click to reveal the answer + fun fact
4. Continue your study session

## Configuration 🔧

Edit `config.json` to customize:

```json
{
  "enable_rewards": true,
  "daily_milestones": [10, 25, 50],
  "weekly_milestones": [50, 150, 300],
  "min_accuracy_for_reward": 75,
  "high_accuracy_threshold": 90,
  "streak_bonus_enabled": true,
  "reward_deck_name": "Reward Trivia",
  "show_animations": true,
  "debug_mode": false
}
```

### Configuration Options

| Setting | Default | Description |
|---------|---------|-------------|
| `enable_rewards` | `true` | Turn rewards on/off |
| `daily_milestones` | `[10, 25, 50]` | Cards studied to trigger daily rewards |
| `weekly_milestones` | `[50, 150, 300]` | Cards studied to trigger weekly rewards |
| `min_accuracy_for_reward` | `75` | Minimum accuracy % for rewards |
| `high_accuracy_threshold` | `90` | Accuracy % for guaranteed rewards |
| `streak_bonus_enabled` | `true` | Allow streaks to earn extra rewards |
| `reward_deck_name` | `"Reward Trivia"` | Deck name for trivia cards |
| `show_animations` | `true` | Display celebration animations |
| `debug_mode` | `false` | Show debug information |

## Adding Custom Trivia 📝

To add your own trivia questions:

1. Open `data/trivia_questions.json`
2. Add questions to the appropriate category:

```json
{
  "category_name": [
    {
      "question": "Your question here? 🎉",
      "answer": "The answer!<br><br><em>Fun fact or explanation.</em>"
    }
  ]
}
```

### Question Format Tips
- Keep questions engaging and age-appropriate
- Use emojis for visual appeal
- Include fun facts in answers for learning value
- Use HTML formatting: `<br>` for line breaks, `<em>` for italics, `<b>` for bold
- Keep questions concise (1-2 sentences)

### Example
```json
{
  "question": "🦋 Do butterflies have taste buds?",
  "answer": "Yes, on their feet! 🦋<br><br><em>Butterflies taste with their feet to decide whether the plant they sit on is good to lay eggs on.</em>"
}
```

## Viewing Statistics 📊

### In Anki
- Go to **Tools → Fun Rewards Stats**
- See your daily progress, weekly totals, and lifetime rewards

### What's Tracked
- Daily cards studied and accuracy
- Current study streak
- Weekly progress and milestones
- Total rewards earned
- Lifetime study statistics

## Troubleshooting 🔍

### Rewards aren't showing up
- Check that `enable_rewards` is `true` in config.json
- Verify you've reached a milestone
- Check your accuracy (must be ≥ 75%)
- Restart Anki

### "Reward Trivia" deck not appearing
- The deck is created automatically on first reward
- Check **Tools → Fun Rewards Stats** to verify tracking is working
- Try studying past the first milestone

### Add-on isn't loading
- Make sure you have Anki 2.1.50 or later
- Check debug mode: set `debug_mode: true` in config.json
- Check Anki's add-on menu for error messages
- Reinstall the add-on

### Performance Issues
- Disable animations: set `show_animations: false`
- Close other add-ons temporarily to test
- Clear your browser cache in Anki

## File Structure 📁

```
fun_rewards/
├── __init__.py              # Main add-on entry point
├── config.json              # Configuration file
├── reward_tracker.py        # Milestone detection & stats
├── trivia_manager.py        # Trivia question management
├── ui_components.py         # Dialog and UI display
├── data/
│   ├── trivia_questions.json   # Trivia question database
│   └── stats.db                # Statistics database (auto-created)
└── README.md                # This file
```

## Tips for Best Results 🌟

1. **Stay Consistent**: Study regularly to hit milestones more frequently
2. **Focus on Accuracy**: Higher accuracy = more rewards! 🎯
3. **Build Streaks**: Get 10+ in a row to unlock bonus rewards
4. **Customize Milestones**: Set lower milestones for more frequent rewards
5. **Add Personal Trivia**: Customize questions to match your study subject

## For Parents & Teachers 👨‍👩‍👧‍👦

This add-on is designed with tweens in mind:
- All trivia is age-appropriate
- Questions spark curiosity without being condescending
- Rewards motivate without creating pressure
- Progress is tracked to build confidence
- No ads or external links

### Suggested Use
- **At Home**: Help kids stay motivated during regular study sessions
- **In Class**: Use as a fun addition to Anki study groups
- **Summer Learning**: Combat summer slide with engaging rewards

## Customization Ideas 💡

### For Language Learning
Add questions about the target language's culture, history, and interesting facts.

### For Science
Include questions about famous scientists, discoveries, and natural phenomena.

### For History
Add timelines, famous figures, and important events with engaging facts.

### For Math
Include number trivia, geometry facts, or famous mathematicians.

## Privacy & Data 🔒

- All data is stored locally on your computer
- No data is sent to external servers
- Statistics are only for your motivation tracking
- You have full control over your data

## Uninstalling

1. Open Anki
2. Go to **Tools → Add-ons → [Select Fun Rewards]**
3. Click **Delete**
4. Restart Anki

Note: Your statistics database will be deleted. Back it up first if you want to keep it.

## Contributing & Feedback 📧

Have suggestions? Found a bug?
- Test the add-on thoroughly
- Document any issues with steps to reproduce
- Suggest new trivia questions
- Share your custom configurations

## License 📄

This add-on is created for educational purposes and is free to use and modify.

## Support 🆘

### Common Questions

**Q: Will rewards affect my card scheduling?**
A: No! Reward cards don't impact your review schedule.

**Q: Can I disable rewards temporarily?**
A: Yes, set `enable_rewards: false` in config.json

**Q: How often should I expect rewards?**
A: With good accuracy and consistency, 1-3 per study session. It depends on your performance!

**Q: Can I use this with other add-ons?**
A: Yes! This add-on is designed to work alongside other add-ons.

**Q: What if I disable the add-on?**
A: All stats remain saved. Re-enable it anytime to continue.

## Changelog 📝

### Version 1.0
- Initial release
- Daily and weekly milestones
- Performance-based reward frequency
- 40+ tween-appropriate trivia questions
- Statistics tracking
- Full customization support

---

**Happy Studying! Keep up the amazing work! 🚀** 

Made with 💙 to help learners stay motivated and having fun.
