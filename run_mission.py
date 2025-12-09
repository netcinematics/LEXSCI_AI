import sys
from lexsci.engine import LexSciMechanism

def main():
    """
    Entry point for the Daily LEXSCI Mission.
    Can be triggered by a cron job (Linux) or Task Scheduler (Windows).
    """
    print("Initializing LEXSCI Protocol...")
    
    # Initialize the Mechanism
    # Default paths are relative to execution, can be absolute in production
    mech = LexSciMechanism(
        vocab_path="data/consensus_vocabulary.json",
        pending_path="data/pending_review.json"
    )
    
    # Run the Cycle
    mech.run_daily_mission()

if __name__ == "__main__":
    main()