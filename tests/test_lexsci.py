import pytest
import json
import os
from unittest.mock import MagicMock, patch
from lexsci.engine import LexSciMechanism

# Mock Data
MOCK_VOCAB = {"test_concept": {"status": "EXACTIFIED"}}
MOCK_EXACT_RESULT = {
    "target_concept": "innovation",
    "status": "EXACTIFIED",
    "lexical_bitz": ["new", "value", "change"],
    "confidence_score": 0.95
}

@pytest.fixture
def mechanism(tmp_path):
    """Create a mechanism instance with temporary file paths."""
    v_path = tmp_path / "vocab.json"
    p_path = tmp_path / "pending.json"
    return LexSciMechanism(vocab_path=str(v_path), pending_path=str(p_path))

def test_file_creation(mechanism):
    """Ensure json files are created on init."""
    assert os.path.exists(mechanism.vocab_path)
    assert os.path.exists(mechanism.pending_path)

def test_load_vocab(mechanism):
    """Test loading vocabulary."""
    with open(mechanism.vocab_path, 'w') as f:
        json.dump(MOCK_VOCAB, f)
    
    loaded = mechanism.load_consensus_vocabulary()
    assert "test_concept" in loaded

@patch("lexsci.engine.genai.GenerativeModel")
def test_exactify_process_success(mock_model_cls, mechanism):
    """Test the AI generation parsing."""
    # Mock the AI response
    mock_response = MagicMock()
    mock_response.text = json.dumps(MOCK_EXACT_RESULT)
    
    mock_instance = mock_model_cls.return_value
    mock_instance.generate_content.return_value = mock_response
    
    # Inject the mock model into our mechanism
    mechanism.model = mock_instance
    
    result = mechanism._exactify_process("innovation")
    assert result['target_concept'] == "innovation"
    assert "lexical_bitz" in result
    assert result['version'] == "LEXSCI_v1"

def test_save_to_pending(mechanism):
    """Test writing to the pending file."""
    mechanism._save_to_pending("innovation", MOCK_EXACT_RESULT)
    
    with open(mechanism.pending_path, 'r') as f:
        data = json.load(f)
    
    assert "innovation" in data
    assert data["innovation"]["confidence_score"] == 0.95