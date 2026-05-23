# Fun Rewards Add-on - Quick Setup Guide 🚀

## Installation Steps (5 minutes)

### 1️⃣ Prepare Files
- Create a new folder named `fun_rewards`
- Place these files inside:
  - `__init__.py`
  - `config.json`
  - `reward_tracker.py`
  - `trivia_manager.py`
  - `ui_components.py`
  - `data/trivia_questions.json`
  - `README.md`

### 2️⃣ Create Data Folder
```
fun_rewards/
├── data/
│   ├── (trivia_questions.json goes here)
│   └── stats.db (created automatically)
```

### 3️⃣ Install in Anki
1. Open **Anki**
2. Click **Tools** → **Add-ons** → **Install Add-on**
3. Paste this add-on code: [Your add-on ID]
   - OR drag & drop the `fun_rewards` folder
4. **Restart Anki**

### 4️⃣ Verify Installation
- Go to **Tools** → **Fun Rewards Stats**
- You should see your statistics
- Ready to start! 🎉

## First Time Use

1. **Study normally** with any Anki deck
2. **Study 10 cards** - First milestone reached!
3. **Get good accuracy** (75%+) - Increases reward chance
4. **Watch for rewards** - Celebration dialog appears
5. **Click to reveal** - Fun trivia question & answer

## Customize (Optional)

Edit `config.json` to change:
- Milestone thresholds
- Accuracy requirements
- Enable/disable animations
- Debug mode for troubleshooting

See `README.md` for all configuration options.

## Add Your Own Trivia

Edit `data/trivia_questions.json`:

```json
{
  "your_category": [
    {
      "question": "Your question? 🎯",
      "answer": "Your answer!<br><br><em>Fun fact here.</em>"
    }
  ]
}
```

## Troubleshooting

**Rewards not showing?**
→ Check config: is `enable_rewards: true`?
→ Verify you hit a milestone
→ Check your accuracy is 75%+

**Add-on not loading?**
→ Verify all files are in the right place
→ Check you have Anki 2.1.50+
→ Set `debug_mode: true` in config.json

**Need help?**
→ See full README.md for detailed guide
→ Check the Troubleshooting section

---

**You're all set! Enjoy your rewards! 🎁**
