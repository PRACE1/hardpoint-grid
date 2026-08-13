#!/usr/bin/env python3
"""
Hardpoint Core v4.1 - Structural Feature Engine
Extracts mathematical, stylometric, and MACRO-STRUCTURAL features.
Pivoted to defeat reference model bias using SentenceTransformers and SpaCy.
"""

import os
import json
import re
import torch
import numpy as np
import spacy
import textstat
from transformers import AutoModelForCausalLM, AutoTokenizer
from tqdm import tqdm

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    import subprocess
    print("[*] Installing sentence-transformers for Thesis Overlap feature...")
    subprocess.run(["python", "-m", "pip", "install", "sentence-transformers", "scikit-learn"])
    from sentence_transformers import SentenceTransformer

from sklearn.metrics.pairwise import cosine_similarity

DATA_IN = "data/adversarial_validation.jsonl"
DATA_OUT = "data/adversarial_feature_matrix.jsonl"
DEVICE = "cpu"

try:
    nlp = spacy.load("en_core_web_sm")
except:
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")

class HardpointFeatureEngine:
    def __init__(self, use_pythia=True):
        self.use_pythia = use_pythia
        if self.use_pythia:
            print("[*] Loading EleutherAI/pythia-160m...")
            self.model = AutoModelForCausalLM.from_pretrained("EleutherAI/pythia-160m").to(DEVICE)
            self.tokenizer = AutoTokenizer.from_pretrained("EleutherAI/pythia-160m")
            self.tokenizer.pad_token = self.tokenizer.eos_token
            self.model.eval()
            
        print("[*] Loading sentence-transformers/all-MiniLM-L6-v2...")
        self.encoder = SentenceTransformer("all-MiniLM-L6-v2")

    def _segment_perplexity(self, text, window_size=50, stride=25):
        if not self.use_pythia: return [0.0]
        tokens = self.tokenizer.encode(text, return_tensors="pt")[0]
        perplexities = []
        for i in range(0, max(1, len(tokens) - window_size + 1), stride):
            window = tokens[i:i + window_size].to(DEVICE)
            if len(window) < 2: continue
            with torch.no_grad():
                outputs = self.model(window.unsqueeze(0), labels=window.unsqueeze(0))
                ppl = torch.exp(outputs.loss).item()
                if not np.isnan(ppl) and not np.isinf(ppl):
                    perplexities.append(ppl)
        if not perplexities:
            perplexities = [0.0]
        return perplexities

    def _skewness(self, data):
        if len(data) < 3 or np.std(data) == 0: return 0.0
        n = len(data)
        mean, std = np.mean(data), np.std(data)
        return (sum((x - mean)**3 for x in data) / n) / (std**3)

    def _error_rate_heuristic(self, text, doc):
        errors = 0
        words = len([t for t in doc if t.is_alpha])
        if words == 0: return 0.0

        for token in doc:
            if token.pos_ == 'NOUN' and token.i > 0:
                prev = doc[token.i - 1]
                if prev.text.lower() in ('a', 'an'):
                    if token.text[0].lower() in 'aeiou' and prev.text.lower() == 'a':
                        errors += 1
                    elif token.text[0].lower() not in 'aeiou' and prev.text.lower() == 'an':
                        errors += 1

        for sent in doc.sents:
            verbs = [t for t in sent if t.pos_ == 'VERB']
            nouns = [t for t in sent if t.pos_ == 'NOUN']
            if len(nouns) == 1 and len(verbs) == 1:
                if nouns[0].text.endswith('s') and not verbs[0].text.endswith('s'):
                    errors += 0.3

        errors += len(re.findall(r'\b(\w+)\s+\1\b', text.lower()))
        errors += len(re.findall(r'[.!?][A-Za-z]', text))
        return (errors / words) * 100

    def _syntactic_depth(self, doc):
        def walk_tree(node, depth):
            if not list(node.children): return depth
            return max(walk_tree(child, depth + 1) for child in node.children)
        
        depths = [walk_tree(sent.root, 0) for sent in doc.sents]
        return np.mean(depths) if depths else 0.0

    # --- NEW STRUCTURAL FEATURES ---
    
    def _thesis_overlap(self, text):
        """Calculates Cosine Similarity between Intro and Conclusion embeddings."""
        paragraphs = [p.strip() for p in text.split('\n\n') if len(p.strip()) > 30]
        if len(paragraphs) < 2:
            return 0.0 # Not enough paragraphs to have an intro/conclusion
            
        intro = paragraphs[0]
        conclusion = paragraphs[-1]
        
        embeddings = self.encoder.encode([intro, conclusion])
        sim = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
        return float(sim)
        
    def _entity_consistency(self, doc, text):
        """Measures how rigidly Named Entities are tracked across the essay."""
        paragraphs = [p.strip() for p in text.split('\n\n') if len(p.strip()) > 30]
        if len(paragraphs) < 2: return 0.0
        
        p_entities = []
        for p in paragraphs:
            p_doc = nlp(p)
            ents = {ent.text.lower() for ent in p_doc.ents if ent.label_ not in ('CARDINAL', 'ORDINAL', 'DATE', 'TIME')}
            p_entities.append(ents)
            
        # Calculate average overlap between consecutive paragraphs
        overlaps = []
        for i in range(len(p_entities) - 1):
            set1, set2 = p_entities[i], p_entities[i+1]
            if len(set1) == 0 and len(set2) == 0: continue
            intersection = len(set1.intersection(set2))
            union = len(set1.union(set2))
            overlaps.append(intersection / union)
            
        return float(np.mean(overlaps)) if overlaps else 0.0

    def _argument_progression(self, doc, text):
        """Tracks the repetition vs progression of root action verbs."""
        paragraphs = [p.strip() for p in text.split('\n\n') if len(p.strip()) > 30]
        if not paragraphs: return 0.0
        
        all_verbs = []
        for p in paragraphs:
            p_doc = nlp(p)
            verbs = [token.lemma_.lower() for token in p_doc if token.pos_ == 'VERB' and token.is_alpha]
            all_verbs.extend(verbs)
            
        if not all_verbs: return 0.0
        
        # Unique verbs vs total verbs (AI restates verbs heavily across paragraphs, Humans drift and use new verbs)
        unique_verb_ratio = len(set(all_verbs)) / len(all_verbs)
        return float(unique_verb_ratio)

    def extract(self, text):
        doc = nlp(text)
        words = text.split()
        features = {}

        # 1. Perplexity (Surface)
        seg_ppls = self._segment_perplexity(text)
        features['ppl_mean'] = np.mean(seg_ppls)
        features['ppl_std'] = np.std(seg_ppls)
        features['ppl_burstiness'] = features['ppl_std'] / features['ppl_mean'] if features['ppl_mean'] > 0 else 0
        features['ppl_skew'] = self._skewness(seg_ppls)

        # 2. Stylometry
        tokens = re.findall(r'\b\w+\b', text.lower())
        features['ttr'] = len(set(tokens)) / len(tokens) if tokens else 0.0
        try: features['flesch'] = textstat.flesch_reading_ease(text)
        except: features['flesch'] = 0.0
        try: features['lix'] = textstat.lix(text)
        except: features['lix'] = 0.0
        
        sentences = list(doc.sents)
        sen_lens = [len(s.text.split()) for s in sentences]
        features['avg_sentence_len'] = np.mean(sen_lens) if sen_lens else 0.0
        features['sentence_len_std'] = np.std(sen_lens) if sen_lens else 0.0
        
        features['punct_ratio'] = sum(1 for c in text if c in '.,!?;:-()[]{}') / len(text) if text else 0.0
        features['function_word_ratio'] = sum(1 for t in tokens if t in {'the','a','an','in','on','at','for','to','of','and','or','but'}) / len(tokens) if tokens else 0.0
        
        # 3. New University Features
        features['syntactic_depth'] = self._syntactic_depth(doc)
        features['error_rate'] = self._error_rate_heuristic(text, doc)
        features['citation_density'] = (len(re.findall(r'\([A-Za-z]+, \d{4}\)', text)) / len(words)) * 100 if words else 0.0
        
        # 4. STRUCTURAL COHERENCE (The Pivot)
        features['thesis_overlap'] = self._thesis_overlap(text)
        features['entity_consistency'] = self._entity_consistency(doc, text)
        features['argument_progression'] = self._argument_progression(doc, text)
        
        features['paragraph_count'] = text.count('\n\n') + 1
        features['question_count'] = text.count('?')
        features['exclamation_count'] = text.count('!')
        
        return list(features.values())

def main():
    if not os.path.exists(DATA_IN):
        print(f"[!] {DATA_IN} missing.")
        return
        
    engine = HardpointFeatureEngine()
    results = []
    
    with open(DATA_IN, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    for line in tqdm(lines, desc="Extracting features"):
        data = json.loads(line)
        feats = engine.extract(data['text'])
        data['features'] = feats
        results.append(data)
        
    with open(DATA_OUT, 'w', encoding='utf-8') as f:
        for r in results:
            f.write(json.dumps(r) + '\n')
            
    print(f"[*] Extraction complete. Saved to {DATA_OUT}")

if __name__ == "__main__":
    main()
