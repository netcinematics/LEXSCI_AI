# LexSci Class Diagram & Execution Flow

This document outlines the structure and execution flow of the LexSci application based on the current codebase.

## Class Diagram

```mermaid
classDiagram
    direction TB
    
    class run_mission {
        +main()
    }

    class LexSciMechanism {
        +String api_key
        +GenerativeModel model
        +String vocab_path
        +String pending_path
        -ensure_files_exist()
        +load_consensus_vocabulary() Dict
        -hunt_target_concept(existing_vocab) String
        -exactify_process(concept) Dict
        -transcode_audio_inputs()
        +run_daily_mission()
        -save_to_pending(concept, data)
        +test_connection()
    }

    class Principles {
        <<Module>>
        +String LEXSCI_SYSTEM_PROMPT
        +get_hunting_prompt(existing_vocab_keys) String
    }

    run_mission ..> LexSciMechanism : Instantiates & Runs
    LexSciMechanism ..> Principles : Uses Prompts
    LexSciMechanism ..> GeminiAPI : External API
    LexSciMechanism ..> FileSystem : Reads/Writes JSON
```

## Execution Flow (`run_daily_mission`)

1.  **Ingest (Phase 0)**:
    *   `_transcode_audio_inputs()` is called to process audio (currently a placeholder).
2.  **Load Truth**:
    *   `load_consensus_vocabulary()` reads the existing approved vocabulary from `data/consensus_vocabulary.json`.
3.  **Hunt (Phase 1)**:
    *   `_hunt_target_concept()` takes existing keys and asks a fresh Gemini agent to find a new target concept (e.g., in AI, Neuroscience, or QM).
    *   Returns a string (e.g., "Dark Matter").
4.  **Exactify (Phase 2)**:
    *   `_exactify_process()` sends the target concept to the main Gemini model (configured with `LEXSCI_SYSTEM_PROMPT`).
    *   Returns a structured dictionary with ontological anchors, misnomer analysis, and lexical "bitz".
5.  **Save**:
    *   `_save_to_pending()` writes the result to `data/pending_review.json` for human arbitration.

## Key Interactions

*   **Logic**: The core logic resides entirely within `LexSciMechanism` in `lexsci/engine.py`.
*   **Prompts**: Prompts are centralized in `lexsci/principles.py`.
*   **State**: State is persisted in simple JSON files (`consensus_vocabulary.json` and `pending_review.json`).
