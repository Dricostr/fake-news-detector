import torch
import torch.nn as nn

class Attention(nn.Module):
    """
    Attention Mechanism simplifié
    """
    def __init__(self, hidden_dim):
        super().__init__()
        self.attn = nn.Linear(hidden_dim, 1)

    def forward(self, outputs):
        # outputs: [batch, seq_len, hidden_dim]
        attn_scores = self.attn(outputs)  # [batch, seq_len, 1]
        attn_weights = torch.softmax(attn_scores, dim=1)
        weighted = torch.sum(attn_weights * outputs, dim=1)  # [batch, hidden_dim]
        return weighted


class BiLSTM_Attention(nn.Module):
    """
    BiLSTM + Attention - VERSION ULTRA ANTI-OVERFITTING
    
    Changements clés:
    - hidden_dim réduit par défaut (64 → 32)
    - dropout augmenté (0.5 → 0.7)
    - Option freeze_embeddings par défaut = True
    - Batch Normalization ajouté
    - Weight normalization optionnel
    """
    def __init__(self, vocab_size, embedding_dim, hidden_dim=32,
                 pretrained_embeddings=None, freeze_embeddings=True,
                 dropout=0.7, num_layers=1, use_weight_norm=False):
        
        super().__init__()

        # ===== EMBEDDING LAYER =====
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)

        if pretrained_embeddings is not None:
            emb_tensor = torch.from_numpy(pretrained_embeddings)
            self.embedding.weight.data[:emb_tensor.shape[0]] = emb_tensor
            print(f"   ✅ Loaded pretrained embeddings: {emb_tensor.shape}")

        # 🔥 GELÉ par défaut pour limiter apprentissage
        if freeze_embeddings:
            self.embedding.weight.requires_grad = False
            print(f"   🔒 Embeddings frozen ({vocab_size * embedding_dim:,} params)")

        # 🔥 Dropout agressif après embedding
        self.emb_dropout = nn.Dropout(dropout)

        # ===== BiLSTM LAYER =====
        self.lstm = nn.LSTM(
            embedding_dim,
            hidden_dim,
            batch_first=True,
            bidirectional=True,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0
        )

        # ===== ATTENTION LAYER =====
        self.attention = Attention(hidden_dim * 2)

        # 🔥 Batch Normalization pour stabilité
        self.batch_norm = nn.BatchNorm1d(hidden_dim * 2)

        # 🔥 Dropout avant classification
        self.dropout = nn.Dropout(dropout)

        # ===== CLASSIFICATION LAYER =====
        self.fc = nn.Linear(hidden_dim * 2, 1)
        
        # 🔥 OPTIONNEL: Weight Normalization (décorrèle magnitude et direction)
        if use_weight_norm:
            self.fc = nn.utils.weight_norm(self.fc)

    def forward(self, x):
        # Embedding: [batch, seq_len] → [batch, seq_len, emb_dim]
        emb = self.embedding(x)
        emb = self.emb_dropout(emb)

        # BiLSTM: [batch, seq_len, emb_dim] → [batch, seq_len, hidden_dim*2]
        lstm_out, _ = self.lstm(emb)

        # Attention: [batch, seq_len, hidden_dim*2] → [batch, hidden_dim*2]
        attn_out = self.attention(lstm_out)
        
        # 🔥 Batch Normalization
        attn_out = self.batch_norm(attn_out)

        # 🔥 Dropout avant classification
        attn_out = self.dropout(attn_out)

        # Classification: [batch, hidden_dim*2] → [batch, 1]
        out = self.fc(attn_out)
        return out


# ============================================
# MODÈLE CNN ULTRA-SIMPLIFIÉ
# ============================================

class SimpleCNN_Classifier(nn.Module):
    """
    Alternative CNN 1D - BEAUCOUP moins de paramètres que BiLSTM
    À utiliser si BiLSTM overfit encore malgré tout
    
    Architecture:
    - 3 Conv1D de tailles différentes (3, 4, 5)
    - Global Max Pooling
    - 1 couche Dense
    - TOTAL: ~500k paramètres vs 2M pour BiLSTM
    """
    def __init__(self, vocab_size, embedding_dim=100, 
                 num_filters=128, pretrained_embeddings=None, 
                 freeze_embeddings=True, dropout=0.6):
        
        super().__init__()
        
        # ===== EMBEDDING =====
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        
        if pretrained_embeddings is not None:
            emb_tensor = torch.from_numpy(pretrained_embeddings)
            self.embedding.weight.data[:emb_tensor.shape[0]] = emb_tensor
            print(f"   ✅ Loaded pretrained embeddings: {emb_tensor.shape}")
        
        if freeze_embeddings:
            self.embedding.weight.requires_grad = False
            print(f"   🔒 Embeddings frozen")
        
        # ===== CONVOLUTIONS =====
        # 3 filtres de tailles différentes pour capturer n-grams variés
        self.conv1 = nn.Conv1d(embedding_dim, num_filters, kernel_size=3, padding=1)
        self.conv2 = nn.Conv1d(embedding_dim, num_filters, kernel_size=4, padding=2)
        self.conv3 = nn.Conv1d(embedding_dim, num_filters, kernel_size=5, padding=2)
        
        # Batch Norm après chaque conv
        self.bn1 = nn.BatchNorm1d(num_filters)
        self.bn2 = nn.BatchNorm1d(num_filters)
        self.bn3 = nn.BatchNorm1d(num_filters)
        
        # ===== DROPOUT =====
        self.dropout = nn.Dropout(dropout)
        
        # ===== CLASSIFICATION =====
        self.fc = nn.Linear(num_filters * 3, 1)
    
    def forward(self, x):
        # Embedding: [batch, seq_len] → [batch, seq_len, emb_dim]
        emb = self.embedding(x)
        
        # Conv1D attend: [batch, emb_dim, seq_len]
        emb = emb.permute(0, 2, 1)
        
        # Apply convolutions + BatchNorm + ReLU
        conv1_out = torch.relu(self.bn1(self.conv1(emb)))
        conv2_out = torch.relu(self.bn2(self.conv2(emb)))
        conv3_out = torch.relu(self.bn3(self.conv3(emb)))
        
        # Global Max Pooling: [batch, num_filters, seq_len] → [batch, num_filters]
        pool1 = torch.max(conv1_out, dim=2)[0]
        pool2 = torch.max(conv2_out, dim=2)[0]
        pool3 = torch.max(conv3_out, dim=2)[0]
        
        # Concatenate: [batch, num_filters*3]
        pooled = torch.cat([pool1, pool2, pool3], dim=1)
        
        # Dropout + Classification
        pooled = self.dropout(pooled)
        out = self.fc(pooled)
        return out


# ============================================
# MODÈLE ULTRA-MINIMAL (dernier recours)
# ============================================

class MinimalClassifier(nn.Module):
    """
    Modèle le plus simple possible pour baseline
    Juste: Embedding → Global Average Pooling → Dense
    
    Utilisez ceci si TOUT overfit. Si ce modèle aussi overfit,
    le problème vient des données elles-mêmes.
    """
    def __init__(self, vocab_size, embedding_dim=100,
                 pretrained_embeddings=None, freeze_embeddings=True,
                 dropout=0.5):
        
        super().__init__()
        
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        
        if pretrained_embeddings is not None:
            emb_tensor = torch.from_numpy(pretrained_embeddings)
            self.embedding.weight.data[:emb_tensor.shape[0]] = emb_tensor
        
        if freeze_embeddings:
            self.embedding.weight.requires_grad = False
        
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(embedding_dim, 1)
    
    def forward(self, x):
        # Embedding
        emb = self.embedding(x)  # [batch, seq_len, emb_dim]
        
        # Global Average Pooling (ignore padding)
        mask = (x != 0).unsqueeze(-1).float()  # [batch, seq_len, 1]
        emb_masked = emb * mask
        pooled = emb_masked.sum(dim=1) / (mask.sum(dim=1) + 1e-9)  # [batch, emb_dim]
        
        # Dropout + Classification
        pooled = self.dropout(pooled)
        out = self.fc(pooled)
        return out


# ============================================
# HELPER: Compter paramètres
# ============================================

def count_parameters(model):
    """
    Affiche statistiques sur les paramètres du modèle
    """
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    frozen = total - trainable
    
    print(f"\n📊 Model Parameters:")
    print(f"   Total:     {total:,}")
    print(f"   Trainable: {trainable:,} ({trainable/total*100:.1f}%)")
    print(f"   Frozen:    {frozen:,} ({frozen/total*100:.1f}%)")
    
    return {"total": total, "trainable": trainable, "frozen": frozen}


if __name__ == "__main__":
    """
    Test rapide des modèles
    """
    import numpy as np
    
    # Paramètres test
    vocab_size = 20001
    embedding_dim = 100
    batch_size = 16
    seq_len = 300
    
    # Fake embeddings
    fake_embeddings = np.random.randn(vocab_size, embedding_dim).astype(np.float32)
    
    # Input test
    x = torch.randint(0, vocab_size, (batch_size, seq_len))
    
    print("="*70)
    print("🧪 TESTING MODELS")
    print("="*70)
    
    # Test BiLSTM
    print("\n1️⃣  BiLSTM_Attention (regularized)")
    model1 = BiLSTM_Attention(
        vocab_size=vocab_size,
        embedding_dim=embedding_dim,
        hidden_dim=32,
        pretrained_embeddings=fake_embeddings,
        freeze_embeddings=True,
        dropout=0.7
    )
    count_parameters(model1)
    out1 = model1(x)
    print(f"   Output shape: {out1.shape}")
    
    # Test CNN
    print("\n2️⃣  SimpleCNN_Classifier")
    model2 = SimpleCNN_Classifier(
        vocab_size=vocab_size,
        embedding_dim=embedding_dim,
        pretrained_embeddings=fake_embeddings,
        freeze_embeddings=True,
        dropout=0.6
    )
    count_parameters(model2)
    out2 = model2(x)
    print(f"   Output shape: {out2.shape}")
    
    # Test Minimal
    print("\n3️⃣  MinimalClassifier")
    model3 = MinimalClassifier(
        vocab_size=vocab_size,
        embedding_dim=embedding_dim,
        pretrained_embeddings=fake_embeddings,
        freeze_embeddings=True,
        dropout=0.5
    )
    count_parameters(model3)
    out3 = model3(x)
    print(f"   Output shape: {out3.shape}")
    
    print("\n✅ All models working correctly!")