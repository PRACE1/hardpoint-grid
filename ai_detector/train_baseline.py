#!/usr/bin/env python3
"""
Hardpoint Core v4.0 - Baseline LR
Trains the fast-fallback logistic regression model on the 20-dim math features.
"""

import os
import json
import pickle
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

DATA_IN = "data/combined_feature_matrix.jsonl"
MODEL_OUT = "models/fallback_lr.pkl"
SCALER_OUT = "models/scaler.pkl"

def main():
    if not os.path.exists(DATA_IN):
        print(f"[!] {DATA_IN} not found.")
        return
        
    print("[*] Loading features...")
    X, y = [], []
    with open(DATA_IN, 'r', encoding='utf-8') as f:
        for line in f:
            data = json.loads(line)
            X.append(data['features'])
            y.append(1 if data['label'] == 'ai' else 0)
            
    X = np.array(X)
    y = np.array(y)
    
    if len(X) < 10:
        print("[!] Insufficient data.")
        return
        
    print(f"[*] Dataset Shape: {X.shape[0]} samples, {X.shape[1]} features.")
    
    pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', LogisticRegression(max_iter=1000, class_weight='balanced'))
    ])
    
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(pipeline, X, y, cv=cv, scoring='accuracy')
    
    print(f"[*] 5-Fold Mean Accuracy: {np.mean(scores):.2%}")
    
    pipeline.fit(X, y)
    
    os.makedirs(os.path.dirname(MODEL_OUT), exist_ok=True)
    with open(MODEL_OUT, 'wb') as f:
        pickle.dump(pipeline, f)
        
    with open(SCALER_OUT, 'wb') as f:
        pickle.dump(pipeline.named_steps['scaler'], f)
        
    print(f"[*] Baseline trained and saved to {MODEL_OUT}")

if __name__ == "__main__":
    main()
