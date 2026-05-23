# trivia_manager.py
# Manages trivia questions, reward cards, and deck operations

import json
import random
from pathlib import Path

class TriviaManager:
    def __init__(self, trivia_path, collection, config):
        self.trivia_path = trivia_path
        self.col = collection
        self.config = config
        self.trivia_questions = self._load_trivia()
        self.used_questions = set()
        self._ensure_reward_deck()
    
    def _load_trivia(self):
        """Load trivia questions from JSON file"""
        if self.trivia_path.exists():
            try:
                with open(self.trivia_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading trivia: {e}")
                return self._get_default_trivia()
        else:
            # Create default trivia file
            default = self._get_default_trivia()
            self.trivia_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.trivia_path, 'w') as f:
                json.dump(default, f, indent=2)
            return default
    
    def _get_default_trivia(self):
        """Default tween-appropriate trivia questions"""
        return {
            "katseye_trivia": [
                {"question": "🎤 Which Katseye member is known for her powerful high notes?", 
                "answer": "Sophia! 🌟<br><br><em>She is often praised for her strong, clear vocals.</em>" },
                {"question": "🌍 What show did Katseye form on?", 
                "answer": "HYBE x Geffen The Debut: Dream Academy! 🎬" },
                {"question": "⭐ How many members are in Katseye?", 
                "answer": "Six talented members! 💫" },
                {"question": "🎶 Which Katseye member is from the United States?", 
                "answer": "Sophia and Daniela! 🇺🇸" },
                {"question": "💃 Which member is known for her standout dance skills?", 
                "answer": "Manon! ✨" },
                {"question": "🎧 What genre does Katseye mainly perform?", 
                "answer": "Pop with global influences! 🌎" },
                {"question": "🌟 What company manages Katseye?", 
                "answer": "HYBE and Geffen Records! 🎵" },
                {"question": "Who is the number#1 Katseye fan?", 
                "answer": "YOU! ✨" },
                {"question": "🎤 Which member is known for her smooth, emotional vocals?", 
                "answer": "Yoonchae! 💖" },
                {"question": "🌈 Which Katseye member is from Japan?", 
                "answer": "Yoonchae! 🇯🇵" },
                {"question": "🎵 What was the name of the final performance song on Dream Academy?", 
                "answer": "“Girls Do not Like” 💫" },
                {"question": "🌟 Which member is known for her bright, bubbly personality?", 
                "answer": "Sophia! ☀️" },
                {"question": "💜 What is Katseye fandom called?", 
                "answer": "It is a portmanteau called EYECONS with EYE from Katseye and ICON! 🎀" },
                {"question": "✨ Which member is praised for her strong stage charisma?", 
                "answer": "Emily! 🔥" },
                {"question": "🌍 What makes Katseye a global girl group?", 
                "answer": "Members come from different countries around the world! 🌎" },
                {"question": "🎬 What is one thing fans are excited to see from Katseye?", 
                "answer": "Their WildWorld Tour! 🎥" },
                {"question": "🎤 Who is known for her stable live singing?", 
                "answer": "Sophia! 🎶" },
                {"question": "💃 Which member often gets praised for her clean dance lines?", 
                "answer": "Manon! 🌟" },
                {"question": "🏆 What was the competition Katseye members participated in?", 
                "answer": "The Debut: Dream Academy! 🎤" },
                {"question": "🌎 How many countries are represented in Katseye?", 
                "answer": "At least four! 🌍" },
                {"question": "🎶 Which member is known for her soft, sweet vocal tone?", 
                "answer": "Sophia! 💕" },
                {"question": "🌟 What do fans call the moment a group officially releases music?", 
                "answer": "Their debut! 🎉" },
                {"question": "🎤 Which member is known for her confident performance style?", 
                "answer": "Emily! 🔥" },
                {"question": "🌍 Why is Katseye considered unique?", 
                "answer": "They were formed through a global audition program! 🌐" },
                {"question": "🎤 How did Katseye members earn their spots?", 
                "answer": "Through performances, challenges, and fan voting! ⭐" },
                { "question": "💜 What do fans love most about Katseye?", 
                "answer": "Their talent, teamwork, and global energy! 🌟" },
                { "question": "🎀 What style is Katseye expected to have?", 
                "answer": "A modern, global pop vibe! 🎶" },
                { "question": "✨ What do fans look forward to seeing during performances?", 
                "answer": "Their outfits, choreography, and vocals! 💫" },
                { "question": "🎵 Which major label is involved in Katseye debut?", 
                "answer": "Geffen Records! 🎧" },
                { "question": "💃 What is one thing Katseye is expected to showcase?", 
                "answer": "Strong, synchronized choreography! 🔥" },
                { "question": "🌈 What makes Katseye performances exciting?", 
                "answer": "Their mix of vocals, dance, and personality! 🎤" },
                { "question": "🎉 What big moment are fans waiting for?", 
                "answer": "Katseye official debut song! 🎶" },
                { "question": "📱 How did fans help shape the group?", 
                "answer": "By voting during Dream Academy! 💜" },
                { "question": "🎤 Which member is known for her expressive facial expressions?", 
                "answer": "Emily! 🌟" },
                { "question": "🌍 Why do fans love global groups like Katseye?", 
                "answer": "They bring together different cultures and talents! 🌎" },
                { "question": "🤝 What is important for a girl group to succeed?", 
                "answer": "Teamwork, practice, and passion! 💖" },
                { "question": "🌟 What do Katseye members train in?", 
                "answer": "Vocals, dance, performance, and teamwork! 🎤" },
                {"question": "🎬 What do fans hope to see in Katseye debut?",
                "answer": "A catchy song and amazing choreography! 💫" },
                {"question": "💪 Which Katseye member trained for years before Dream Academy, showing huge dedication to improving her vocals?", 
                "answer": "Sophia! 🎤<br><br><em>She practiced constantly and pushed herself to grow as a singer.</em>" },
                {"question": "🌟 Which member struggled with confidence early on but kept working until she shined on stage?", 
                "answer": "Emily! ✨<br><br><em>She overcame nerves and became known for her strong stage presence.</em>" },
                {"question": "🎶 Who practiced dancing every day to improve her technique, even when she felt behind others?", 
                "answer": "Manon! 💃<br><br><em>Her hard work helped her become one of the cleanest dancers in the group.</em>" },
                {"question": "🔥 Which member pushed through tough evaluations and kept improving even when feedback was hard to hear?", 
                "answer": "Yoonchae! 🌸<br><br><em>She used every critique to grow stronger.</em>" },
                {"question": "🌍 How many Katseye members had to move far from home to chase their dream?", 
                "answer": "All of them! ✈️<br><br><em>They left their countries to train and compete.</em>" },
                {"question": "💔 Which member did not always rank high but kept fighting until the very end?", 
                "answer": "Daniela! ⭐<br><br><em>Her determination helped her rise when it mattered most.</em>" },
                {"question": "⏳ What did the members do when they felt exhausted during training?", 
                "answer": "They kept practicing! 💫<br><br><em>Dedication was key to their success.</em>" },
                {"question": "🎤 Which member showed huge improvement in vocal stability throughout the competition?", 
                "answer": "Sophia! 🌟<br><br><em>Her consistency impressed judges and fans.</em>" },
                {"question": "🤝 What did the members rely on when challenges felt overwhelming?", 
                "answer": "Each other! 💜<br><br><em>Teamwork helped them stay strong.</em>" },
                {"question": "🌈 Which member kept smiling and giving her best even after tough rehearsals?", 
                "answer": "Emily! 😊<br><br><em>Her positivity inspired the group.</em>" },
                {"question": "🎵 How many hours a day did members often practice during Dream Academy?", 
                "answer": "Sometimes 10+ hours! ⏰<br><br><em>They trained intensely to improve.</em>" },
                {"question": "💫 Which member stepped out of her comfort zone to try new styles of performance?", 
                "answer": "Manon! 🌟<br><br><em>She embraced challenges to grow.</em>" },
                {"question": "🔥 What did the members do when choreography felt too difficult?", 
                "answer": "They practiced until it clicked! 💃<br><br><em>They never gave up.</em>" },
                {"question": "💖 Which member pushed through emotional moments to deliver powerful performances?", 
                "answer": "Daniela! 🌼<br><br><em>She showed strength even when things were tough.</em>" },
                {"question": "🌙 What kept the members motivated through setbacks?", 
                "answer": "Their dream of debuting! 🌟<br><br><em>They worked hard to make it real.</em>" }
            ],
            "concert_seating_trivia": [
            { "question": "🎟️  What do you call the section closest to the stage, usually on the same level as the performers?", 
            "answer": "The Floor! 🌟<br><br><em>These seats are super close and great for fans who want to be near the action.</em>" },
            { "question": "🏟️  What is the name of the first elevated seating area that wraps around the arena?", 
            "answer": "The Lower Bowl! 🎶<br><br><em>These seats give a great view without being too far away.</em>" },
            { "question": "🔭 What do you call the highest regular seating area in an arena?", 
            "answer": "The Upper Bowl! 🌙<br><br><em>These seats are higher up but still offer a full view of the stage.</em>" },
            { "question": "✨ What special seating area often includes perks like early entry or exclusive lounges?",
            "answer": "The VIP Section! 💎<br><br><em>These seats are for fans who want a premium experience.</em>" },
            { "question": "🔥 What is the standing room area directly in front of the stage called?", 
            "answer": "The Pit! 🎤<br><br><em>Fans here stand the whole time and are closest to the performers.</em>" },
            { "question": "🎫 What do you call the mid level seats that are often smaller sections with great views?", 
            "answer": "Loge Seats! 🌟<br><br><em>They are between the lower and upper bowl and feel more private.</em>" },
            { "question": "🍿 Which seating area usually includes access to nicer lounges, food, and comfy seats?",
            "answer": "Club Seats! 💼<br><br><em>These are premium seats with extra perks.</em>" }, 
            { "question": "🏆 What do you call private rooms in an arena where groups can watch the show together?",
            "answer": "Suites! 🎉<br><br><em>They are like mini living rooms with a view of the stage.</em>" },
            { "question": "🚶 What type of ticket lets fans choose their own spot instead of having assigned seats?",
            "answer": "General Admission! 🎟️i<br><br><em>These areas are usually standing room only.</em>" },
            { "question": "🌙 What is the upper level seating area that hangs over the lower sections called?", 
            "answer": "The Balcony! 🎵<br><br><em>These seats are high up but offer a wide view of the whole arena.</em>" },
            { "question": "📸 What section is reserved for photographers and media during concerts?", 
            "answer": "The Press Area! 📰<br><br><em>It is usually near the front for great camera angles.</em>" }
            ]
        }
    
    def _ensure_reward_deck(self):
        """Create reward deck if it doesn't exist"""
        deck_name = self.config['reward_deck_name']
        try:
            deck_id = self.col.decks.id(deck_name)
            # Deck exists or has been created
        except Exception as e:
            print(f"Error ensuring reward deck: {e}")
    
    def get_reward_card(self):
        """Get a random unused trivia question"""
        # Flatten all questions
        all_questions = []
        for category, questions in self.trivia_questions.items():
            all_questions.extend(questions)
        
        # Find unused questions
        unused = [q for q in all_questions if q['question'] not in self.used_questions]
        
        # If all used, reset
        if not unused:
            self.used_questions.clear()
            unused = all_questions
        
        # Select random question
        if unused:
            question = random.choice(unused)
            self.used_questions.add(question['question'])
            return question
        
        return None
    
    def add_reward_card_to_deck(self, question_data):
        """Add a trivia card to the reward deck"""
        try:
            deck_name = self.config['reward_deck_name']
            deck_id = self.col.decks.id(deck_name)
            
            # Get the model (note type)
            model = self._get_or_create_trivia_model()
            
            # Create a note
            note = self.col.new_note(model)
            note['Front'] = question_data['question']
            note['Back'] = question_data['answer']
            
            # Add note to collection and deck
            self.col.add_note(note, deck_id)
            self.col.save()
            
            return True
        except Exception as e:
            print(f"Error adding reward card: {e}")
            return False
    
    def _get_or_create_trivia_model(self):
        """Get or create the trivia note type"""
        try:
            models = self.col.models
            
            # Check if model exists
            for model in models.all():
                if model['name'] == 'Fun Trivia':
                    return model
            
            # Create new model
            model = models.new('Fun Trivia')
            
            # Add fields
            fld = models.newField('Front')
            models.addField(model, fld)
            
            fld = models.newField('Back')
            models.addField(model, fld)
            
            # Add template
            template = models.newTemplate('Trivia')
            template['qfmt'] = '{{Front}}'
            template['afmt'] = '{{FrontSide}}<br><hr><br>{{Back}}'
            models.addTemplate(model, template)
            
            # Add model
            models.add(model)
            
            return model
        except Exception as e:
            print(f"Error with trivia model: {e}")
            return None
