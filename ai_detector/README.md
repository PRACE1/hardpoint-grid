# HardPoint Grid: Sovereign AI Text Detector

A local, sovereign AI text detection pipeline designed for FERPA-compliant academic integrity scanning and enterprise data auditing without relying on external APIs (e.g., OpenAI, Anthropic). 

This module runs inference **entirely on a local CPU**, removing cloud egress costs and eliminating data privacy risks.

## Architecture Stack
- **Base Embeddings:** Frozen `MiniLM-L6-v2` (384-dimensional dense vectors)
- **Coherence & Burstiness:** `Pythia-160M` rolling-window perplexity baseline
- **Classifier:** Custom MLP Head (Logistic Regression baseline for rapid local training)

## Design Philosophy
Standard perplexity-based detectors (like GPTZero) fail against "humanized" Claude outputs or adversarially crafted text. 
HardPoint's AI Detector focuses on **structural coherence features** rather than purely token-level probability distributions. By freezing the BERT base and only updating the classification head, we can train a highly accurate adversarial detection model on a consumer CPU in under 15 minutes.

## Files
- `hardpoint_features.py`: Extracts the 404-dimensional feature matrix (including Pythia perplexity scores and MiniLM dense embeddings) from raw JSONL text samples.
- `train_baseline.py`: Trains the Logistic Regression classifier on the extracted feature matrix to generate the final classification weights.

## License
Licensed under the Apache License 2.0 (see root LICENSE).
