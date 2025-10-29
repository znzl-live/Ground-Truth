# Ground Truth Tagging Data

## Purpose

AI models and audio analysis scripts, like the one in this project, are excellent at extracting *objective* features from audio (e.g., `spectral_centroid`, `attack_ms`, `harmonicity`). However, they struggle to understand *subjective, human* concepts like "Warmth," "Grittiness," or "Air."

To train or validate a model that can predict these subjective qualities, it needs "ground truth" data. This `ground_truth_tags.json` file provides that human-validated data.

## How It Works

1.  **Filename (The "Analysis"):** The `filename` (e.g., `Tonal_Pluck_Medium_Present_Full_Complex.wav`) represents the *objective analysis* performed by the `AudioAnalyzer` and `PresetSorter`.
2.  **Tags (The "Ground Truth"):** The `tags` array (e.g., `["Gritty", "Growl", "Mid-Range"]`) represents the *subjective, human-perceived* qualities of that same sound.

This file creates a direct link between machine analysis and human perception, which is essential for building and evaluating a successful preset qualification model.