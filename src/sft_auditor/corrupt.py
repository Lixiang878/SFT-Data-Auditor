"""Synthetic bad-data generator for demos and tests."""

from __future__ import annotations

import random

from .models import Sample

__all__ = ["generate_mixed"]


def generate_mixed(n: int = 50, seed: int = 0) -> list[Sample]:
    """Generate a deliberately dirty dataset with realistic problems.

    Mixes clean samples with ones that fail structure, length, PII, prompt
    leak, and near-duplicate rules. Used for the offline demo and tests.
    """
    rng = random.Random(seed)
    samples: list[Sample] = []
    templates = [
        ("What is {topic}?", "{topic} is a concept in its field.", "I recall the definition of {topic}."),
        ("Explain {topic} simply.", "Sure, {topic} can be understood as follows...", None),
        ("How does {topic} work?", "The mechanism of {topic} involves...", "Breaking down {topic}..."),
    ]
    topics = ["entropy", "backpropagation", "attention", "gradient descent",
              "convolution", "regularisation", "embeddings", "tokens",
              "diffusion", "reinforcement learning"]

    for i in range(n):
        roll = rng.random()
        if roll < 0.08:
            # empty query (structure error)
            samples.append(Sample(i, "", "some answer", "thinking"))
        elif roll < 0.16:
            # empty response (structure error)
            samples.append(Sample(i, "Valid question?", "", "thinking"))
        elif roll < 0.24:
            # PII in response
            q = "How do I reset my password?"
            r = "Contact support at alice@example.com or call 13800138000."
            samples.append(Sample(i, q, r, None))
        elif roll < 0.32:
            # prompt leak canned phrase
            q = "What is the capital of France?"
            r = "As an AI language model, I can tell you Paris is the capital."
            samples.append(Sample(i, q, r, None))
        elif roll < 0.40:
            # near-duplicate (copy of a prior query)
            if samples:
                dup = samples[-1]
                samples.append(Sample(i, dup.query, "different answer", None))
            else:
                samples.append(Sample(i, "placeholder question", "answer", None))
        else:
            tmpl = rng.choice(templates)
            topic = rng.choice(topics)
            q = tmpl[0].format(topic=topic)
            r = tmpl[1].format(topic=topic) if tmpl[1] else ""
            t = tmpl[2].format(topic=topic) if tmpl[2] else ""
            samples.append(Sample(i, q, r, t if t else ""))
    return samples
