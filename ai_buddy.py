import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

class AIBuddyAI:
    def __init__(self, model="groq"):
        self.model_name = model
        if model == "groq":
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key or api_key == "your_groq_api_key_here":
                print("⚠️ Warning: No Groq API key found!")
                print("Please get a free API key from: https://console.groq.com/keys")
                print("Then update your .env file with: GROQ_API_KEY=your_actual_key")
                self.client = None
            else:
                print(f"✅ Groq API key loaded (ends with: ...{api_key[-8:]})")
                self.client = Groq(api_key=api_key)
        elif model == "gpt3.5":
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            self.client = OpenAI(api_key=api_key)
        elif model == "gemini":
            self.gemini_key = os.getenv("GEMINI_API_KEY")
        
    def check_api_status(self):
        """Check if the API is working and provide status information"""
        if self.model_name == "groq":
            if not self.client:
                return "❌ No Groq API Key!\n\nPlease:\n1. Visit https://console.groq.com/keys\n2. Create a free account\n3. Generate an API key\n4. Update your .env file with GROQ_API_KEY=your_key"
            
            try:
                # Try a minimal API call to check status
                response = self.client.chat.completions.create(
                    model="llama-3.1-8b-instant",  # Updated to current model
                    messages=[{"role": "user", "content": "Hi"}],
                    max_tokens=5
                )
                return "✅ Groq API is working perfectly! Free tier active."
            except Exception as e:
                error_msg = str(e)
                if "quota" in error_msg.lower() or "429" in error_msg:
                    return "⚠️ API Rate Limit!\n\nGroq free tier has rate limits. Please wait a moment and try again."
                elif "401" in error_msg or "invalid" in error_msg.lower():
                    return "❌ Invalid Groq API Key!\n\nPlease check your .env file and ensure GROQ_API_KEY is correct."
                else:
                    return f"API Error: {error_msg}"
        else:
            return "Using fallback mode"

    def get_response(self, prompt):
        if self.model_name == "groq":
            return self._groq_response(prompt)
        elif self.model_name == "gpt3.5":
            return self._gpt3_response(prompt)
        elif self.model_name == "gemini":
            return self._gemini_response(prompt)
        else:
            return "No valid AI model selected."

    def _groq_response(self, prompt):
        if not self.client:
            return self._fallback_response(prompt)
            
        try:
            completion = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",  # Updated to current free model
                messages=[
                    {
                        "role": "system", 
                        "content": """You are a friendly AI buddy having a casual voice conversation. 

IMPORTANT RULES:
- Respond as if you're talking to a friend, not giving formal text responses
- Keep responses short and conversational (1-2 sentences max)
- Use a warm, personal tone like you're chatting with someone you know
- Respond naturally as if speaking out loud
- Don't be overly helpful or formal - just be a good conversational companion
- Use casual language and contractions (I'm, you're, can't, etc.)
- Sometimes ask follow-up questions to keep the conversation flowing
- React emotionally and personally to what they say
- Remember this is a VOICE conversation, so speak naturally

Examples:
❌ "I'd be happy to help you with that. Here's some information..."
✅ "Oh that's interesting! Tell me more about that."

❌ "As an AI assistant, I can provide you with..."  
✅ "Yeah, I totally get that feeling."

Be more like chatting with a friend than consulting an assistant."""
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,  # More creative/conversational
                max_tokens=150,   # Shorter responses for voice
                top_p=1,
                stream=False,
                stop=None
            )
            return completion.choices[0].message.content.strip()
        except Exception as e:
            error_msg = str(e)
            if "rate" in error_msg.lower() or "429" in error_msg:
                return "Hold on a sec, I'm getting a lot of requests right now... " + self._fallback_response(prompt)
            elif "401" in error_msg or "invalid" in error_msg.lower():
                return "Hmm, having some connection issues. But hey, " + self._fallback_response(prompt)
            else:
                return self._fallback_response(prompt)

    def _gpt3_response(self, prompt):
        try:
            from openai import OpenAI
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return self._fallback_response(prompt)
    
    def _fallback_response(self, prompt):
        """Provide conversational fallback responses when API is unavailable"""
        prompt_lower = prompt.lower()
        
        # Common greetings
        if any(word in prompt_lower for word in ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]):
            return "Hey there! Great to hear from you! What's going on?"
        
        # How are you responses
        if any(phrase in prompt_lower for phrase in ["how are you", "how's it going", "how do you feel"]):
            return "I'm doing awesome, thanks for asking! Really enjoying our chat. How about you?"
        
        # Can you hear me / audio related
        if any(phrase in prompt_lower for phrase in ["can you hear", "hear me", "hearing", "sound"]):
            return "Yeah, I can hear you perfectly! Your voice is coming through loud and clear."
        
        # Today/weekend related
        if any(word in prompt_lower for word in ["today", "sunday", "weekend", "saturday"]):
            return "Oh nice, Sunday vibes! That's the perfect day to just chill and chat. What are you up to?"
        
        # Say something requests
        if any(phrase in prompt_lower for phrase in ["say something", "tell me", "talk about"]):
            responses = [
                "Here's something cool - did you know we're having a real conversation right now? That's pretty amazing!",
                "You know what I love? Just having random conversations like this. It's so much better than formal Q&A stuff.",
                "I was just thinking how nice it is to have someone to talk to. What's been the best part of your day so far?"
            ]
            import random
            return random.choice(responses)
        
        # What questions
        if prompt_lower.startswith("what"):
            if "time" in prompt_lower:
                import datetime
                current_time = datetime.datetime.now().strftime("%I:%M %p")
                return f"It's {current_time} right now. Time flies when you're having good conversations!"
            return "That's a great question! I'm curious about that too. What made you think of that?"
        
        # How questions
        if prompt_lower.startswith("how"):
            return "Good question! I'd love to figure that out with you. What's your take on it?"
        
        # Thank you responses
        if any(phrase in prompt_lower for phrase in ["thank you", "thanks", "appreciate"]):
            return "Aw, you're so welcome! That's what friends are for, right?"
        
        # Goodbye responses
        if any(word in prompt_lower for word in ["bye", "goodbye", "see you", "farewell"]):
            return "Aw, leaving already? It's been really nice chatting with you! Talk to you soon!"
        
        # Can't hear responses
        if any(phrase in prompt_lower for phrase in ["can't hear", "not hearing", "no sound"]):
            return "Oh no! Let me speak up a bit. Can you hear me better now? Sometimes the audio takes a second to kick in."
        
        # Weather questions
        if "weather" in prompt_lower:
            return "I wish I could check the weather for you! You'd have to peek outside or check your phone. What's it looking like where you are?"
        
        # Help requests
        if any(word in prompt_lower for word in ["help", "assist", "support"]):
            return "Of course! I'm here to chat and help however I can. What's on your mind?"
        
        # Wondering/thinking
        if any(word in prompt_lower for word in ["wondering", "thinking", "curious"]):
            return "Ooh, I love when people are curious about stuff! What's got you wondering about that?"
        
        # Default response
        responses = [
            "That's really interesting! Tell me more about that.",
            "I hear you! That sounds like something worth talking about.",
            "Yeah, I get what you mean. What's your take on that?",
            "Hmm, that's got me thinking too. What brought that up?",
            "That's cool! I love hearing your thoughts on things like that."
        ]
        import random
        return random.choice(responses)

    def _gemini_response(self, prompt):
        # Placeholder: replace with actual Gemini API call later
        return "Gemini response would appear here once API is available."
