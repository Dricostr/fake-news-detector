import os
import pickle
import re
import sys
from pathlib import Path

import numpy as np
import torch

# Fix de compatibilité pour les tokenizers Keras picklés avec un ancien chemin de module
try:
    # Si ce chemin existe déjà avec la version de Keras/TensorFlow installée, on ne fait rien
    import keras.src.legacy.preprocessing.text  # type: ignore
except Exception:
    # On redirige keras.src.legacy.preprocessing.text vers keras.preprocessing.text
    import types
    import importlib

    real_text_mod = importlib.import_module("keras.preprocessing.text")

    # Créer/armer la hiérarchie de modules
    keras_src = sys.modules.get("keras.src")
    if keras_src is None:
        keras_src = types.ModuleType("keras.src")
        keras_src.__path__ = []  # marquer comme package
        sys.modules["keras.src"] = keras_src

    keras_legacy = sys.modules.get("keras.src.legacy")
    if keras_legacy is None:
        keras_legacy = types.ModuleType("keras.src.legacy")
        keras_legacy.__path__ = []
        sys.modules["keras.src.legacy"] = keras_legacy

    keras_preproc = sys.modules.get("keras.src.legacy.preprocessing")
    if keras_preproc is None:
        keras_preproc = types.ModuleType("keras.src.legacy.preprocessing")
        keras_preproc.__path__ = []
        sys.modules["keras.src.legacy.preprocessing"] = keras_preproc

    # Sous-module text qui pointe vers le vrai module
    keras_preproc_text = types.ModuleType("keras.src.legacy.preprocessing.text")
    # Copier les attributs du vrai module (notamment Tokenizer)
    for name in dir(real_text_mod):
        setattr(keras_preproc_text, name, getattr(real_text_mod, name))

    sys.modules["keras.src.legacy.preprocessing.text"] = keras_preproc_text

# Base paths (avoid reliance on CWD inside container)
BASE_DIR = Path(__file__).resolve().parents[2]  # /app
MODEL_PATH = BASE_DIR / "outputs" / "model.pt"
TOKENIZER_DIR = BASE_DIR / "data" / "processed"

# Configuration
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MAX_LEN = 300

# Global cache
MODEL = None
TOKENIZER = None

def clean_text(text: str) -> str:
    """Nettoie et prétraite le texte."""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\S+@\S+', '', text)
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'[^a-zA-Z\s.,!?]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def get_latest_tokenizer():
    """Trouve le tokenizer le plus récent dans data/processed."""
    if not TOKENIZER_DIR.exists():
        raise FileNotFoundError(f"Directory {TOKENIZER_DIR} not found")

    # Priorité aux fichiers versionnés tokenizer_*.pkl, sinon tokenizer.pkl
    candidates = list(TOKENIZER_DIR.glob("tokenizer_*.pkl"))
    if not candidates:
        default_tok = TOKENIZER_DIR / "tokenizer.pkl"
        if default_tok.exists():
            candidates = [default_tok]

    if not candidates:
        raise FileNotFoundError(
            f"No tokenizer found in {TOKENIZER_DIR}. Expected tokenizer_*.pkl or tokenizer.pkl"
        )

    latest = max(candidates, key=os.path.getmtime)
    print(f"[INFO] Loading tokenizer: {latest}")

    with open(latest, "rb") as f:
        return pickle.load(f)

def load_model():
    """Charge le modèle BiLSTM_Attention"""
    try:
        # Import dynamique pour éviter les erreurs si model.py n'existe pas
        from models.model import BiLSTM_Attention
    except ImportError:
        raise ImportError("models/model.py not found. Ask your teammate for BiLSTM_Attention class.")
    
    # Charger le tokenizer
    tokenizer = get_latest_tokenizer()
    
    # Charger les poids pour déterminer la taille du vocabulaire attendue
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model weights not found at {MODEL_PATH}")
    
    checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
    
    # Déterminer vocab_size depuis le checkpoint (taille de embedding.weight)
    if isinstance(checkpoint, dict) and 'embedding.weight' in checkpoint:
        vocab_size = checkpoint['embedding.weight'].shape[0]
    elif isinstance(checkpoint, dict):
        # Si c'est un state_dict complet
        vocab_size = checkpoint.get('embedding.weight', torch.empty(0)).shape[0]
    else:
        # Si c'est directement un state_dict
        vocab_size = checkpoint['embedding.weight'].shape[0]
    
    print(f"[INFO] Model vocab_size from checkpoint: {vocab_size}")
    print(f"[INFO] Tokenizer vocab_size: {len(tokenizer.word_index) + 1}")
    
    # Initialiser le modèle avec la taille du vocabulaire du checkpoint
    model = BiLSTM_Attention(
        vocab_size=vocab_size,
        embedding_dim=100,
        hidden_dim=32,
        pretrained_embeddings=None,  # Ou charger GloVe si disponible
        freeze_embeddings=True,
        dropout=0.7
    )
    
    # Charger les poids
    if isinstance(checkpoint, dict) and 'embedding.weight' in checkpoint:
        model.load_state_dict(checkpoint)
    else:
        model.load_state_dict(checkpoint)
    
    model.to(DEVICE)
    model.eval()
    
    print(f"[INFO] Model loaded from {MODEL_PATH}")
    return model, tokenizer

def load_resources():
    """Charge le modèle et le tokenizer (avec cache)"""
    global MODEL, TOKENIZER
    
    if MODEL is not None and TOKENIZER is not None:
        return MODEL, TOKENIZER
    
    MODEL, TOKENIZER = load_model()
    return MODEL, TOKENIZER

class MLService:
    """Service de prédiction avec le vrai modèle PyTorch"""
    
    @staticmethod
    def predict_fake_news(news_text: str) -> dict:
        """
        Prédit si une news est fake ou réelle.
        
        Args:
            news_text: Texte de l'article
            
        Returns:
            dict: {"result": "fake" | "real", "confidence_score": float}
        """
        try:
            # Charger les ressources
            model, tokenizer = load_resources()
            
            # Prétraiter le texte
            cleaned = clean_text(news_text)
            if not cleaned:
                raise ValueError("Empty text after cleaning")
            
            # Tokenizer
            seq = tokenizer.texts_to_sequences([cleaned])
            if not seq or not seq[0]:
                raise ValueError("Tokenizer returned empty sequence")

            seq_np = np.array(seq[0])
            
            # Padding/Truncation
            if len(seq_np) > MAX_LEN:
                seq_np = seq_np[:MAX_LEN]
            elif len(seq_np) < MAX_LEN:
                seq_np = np.pad(seq_np, (0, MAX_LEN - len(seq_np)), 'constant')
            
            # Convertir en tensor
            tensor_input = torch.from_numpy(np.array([seq_np])).long().to(DEVICE)
            
            # Prédiction
            with torch.no_grad():
                logits = model(tensor_input)
                probs = torch.sigmoid(logits).item()
            
            # Interprétation (1 = FAKE, 0 = REAL)
            is_fake = probs > 0.5
            label = "fake" if is_fake else "real"
            confidence = probs if is_fake else (1 - probs)
            
            return {
                "result": label,
                "confidence_score": round(confidence, 2)
            }
            
        except Exception as e:
            print(f"[ERROR] Prediction failed: {e}")
            # Fallback en cas d'erreur
            return {
                "result": "real",
                "confidence_score": 0.5
            }

ml_service = MLService()