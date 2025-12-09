import json
import os
import datetime
import logging
from typing import Dict, List, Optional

# --- CRITICAL IMPORTS FOR GEMINI ---
import google.generativeai as genai
from dotenv import load_dotenv

# Import Principles from the local package
from .principles import LEXSCI_SYSTEM_PROMPT, get_hunting_prompt

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - LEXSCI - %(message)s')
logger = logging.getLogger(__name__)

class LexSciMechanism:
    def __init__(self, vocab_path: str = "vocabulary/consensus.json", pending_path: str = "vocabulary/pending_review.json"):
        # 1. Load Environment Variables (looks for .env file)
        load_dotenv()
        
        # 2. Retrieve API Key
        self.api_key = os.getenv("GEMINI_API_KEY")
        
        # 3. Configure Gemini
        if not self.api_key:
            logger.warning("No GEMINI_API_KEY found in environment variables. Model will not function.")
            self.model = None
        else:
            try:
                genai.configure(api_key=self.api_key)
                # Initialize the specific model for Exactification
                self.model = genai.GenerativeModel(
                    'gemini-2.5-flash', 
                    system_instruction=LEXSCI_SYSTEM_PROMPT
                )
                logger.info("Gemini Model configured successfully.")
            except Exception as e:
                logger.error(f"Error configuring Gemini: {e}")
                self.model = None
        
        self.vocab_path = vocab_path
        self.pending_path = pending_path
        self._ensure_files_exist()

    def _ensure_files_exist(self):
        """Ensures the JSON storage files exist to prevent FileNotFoundError."""
        for path in [self.vocab_path, self.pending_path]:
            if not os.path.exists(path):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w') as f:
                    json.dump({}, f)

    def load_consensus_vocabulary(self) -> Dict:
        """Reads the human-approved vocabulary."""
        try:
            with open(self.vocab_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}

    def _hunt_target_concept(self, existing_vocab: List[str]) -> str:
        """
        Phase 1: The Hunt.
        Uses the AI and Google Search (implicitly) to find a concept needing exactification.
        """
        if not self.model:
            logger.error("Cannot hunt: Model not initialized.")
            return "LEXICAL_UNDEFINED"

        logger.info("Initiating Concept Hunt...")
        
        hunt_prompt = get_hunting_prompt(existing_vocab)
        
        try:
            # We instantiate a fresh model connection for the hunt
            hunter_model = genai.GenerativeModel('gemini-2.5-flash')
            
            # The Hunter agent uses the prompt to guide its search and selection
            response = hunter_model.generate_content(hunt_prompt)
            target = response.text.strip().replace('"', '').replace("'", "")
            #target = "Dark Matter"
            
            logger.info(f"Target Acquired: {target}")
            return target
        except Exception as e:
            logger.error(f"Hunt failed: {e}")
            return "LEXICAL_UNDEFINED"

    def _exactify_process(self, concept: str) -> Dict:
        """
        Phase 2: The Exactification Loop.
        Applies principles to the target concept, generating the structured JSON.
        """
        if not self.model:
            return {"error": "Model not initialized"}

        logger.info(f"Running Exactification Protocols on: {concept}")
        
        prompt = f"TARGET CONCEPT: {concept}. Perform LEXSCI Exactification now."
        
        try:
            response = self.model.generate_content(prompt)
            # response = "```json{}```"
            
            # Clean generic markdown fences if present (```json ... ```)
            clean_text = response.text.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_text)
            
            # Add metadata
            data['timestamp'] = datetime.datetime.now().isoformat()
            data['version'] = "LEXSCI_v2.0"
            return data
        except Exception as e:
            logger.error(f"Exactification failed: {e}")
            return {"error": str(e), "concept": concept}

    def _transcode_audio_inputs(self):
        """
        Phase 0: Ingest.
        Placeholder for future audio transcode implementation (Speech-to-Text).
        """
        logger.info("Scanning audio inputs (Placeholder)... No new audio streams.")

    def run_daily_mission(self):
        """
        The Main Cycle: Ingest -> Hunt -> Exactify -> Save.
        """
        logger.info("=== STARTING DAILY LEXSCI MISSION ===")
        
        # 1. Ingest Audio / Update Inputs
        self._transcode_audio_inputs()
        
        # 2. Load Human Truth (Consensus)
        vocab = self.load_consensus_vocabulary()
        existing_keys = list(vocab.keys())
        
        # 3. Hunt
        target_concept = self._hunt_target_concept(existing_keys)
        
        if target_concept == "LEXICAL_UNDEFINED":
            logger.warning("Mission Aborted: No target found.")
            return

        # 4. Exactify
        result = self._exactify_process(target_concept)
        # TODO if error do no save to pending.
        
        # 5. Save to Pending (Human Loop)
        self._save_to_pending(target_concept, result)
        
        logger.info("=== MISSION COMPLETE. AWAITING HUMAN ARBITRATION ===")

    def _save_to_pending(self, concept: str, data: Dict):
        """Appends the result to the pending review file."""
        try:
            with open(self.pending_path, 'r+') as f:
                try:
                    pending = json.load(f)
                except json.JSONDecodeError:
                    pending = {}
                
                pending[concept] = data
                
                f.seek(0)
                json.dump(pending, f, indent=4)
                f.truncate()
        except FileNotFoundError:
            # Create if it somehow disappeared
            with open(self.pending_path, 'w') as f:
                json.dump({concept: data}, f, indent=4)
                
        logger.info(f"Concept '{concept}' saved to Pending Review.")

    def test_connection(self):
        """
        Verifies the library is imported and the API key is recognized.
        """
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] LEXSCI SYSTEM CHECK...")
        print(f"[{timestamp}] CORE LIBRARY IMPORTED SUCCESSFULLY.")
        
        if self.model:
             print(f"[{timestamp}] GEMINI API: CONNECTED")
        else:
             print(f"[{timestamp}] GEMINI API: DISCONNECTED (Check .env for key)")
             
        print(f"[{timestamp}] READY FOR MISSION.")