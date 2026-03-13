"""
InsightFlow AI – NLP Analysis Pipeline
Handles sentiment analysis, topic modeling, keyword extraction, emotion detection.
"""

import json
import re

from utils.text_cleaner import clean_text, truncate_text

# ─── Availability checks ──────────────────────────────────────────────────────
try:
    import torch  # noqa
    _TORCH_AVAILABLE = True
except ImportError:
    _TORCH_AVAILABLE = False

try:
    import transformers  # noqa
    _TRANSFORMERS_AVAILABLE = True
except ImportError:
    _TRANSFORMERS_AVAILABLE = False

_NLP_AVAILABLE = _TORCH_AVAILABLE and _TRANSFORMERS_AVAILABLE

if not _NLP_AVAILABLE:
    print("[NLP] PyTorch/Transformers not available. Using rule-based fallback analysis.")

# ─── Rule-based fallback lexicons ────────────────────────────────────────────
_POS_WORDS = {
    "excellent", "amazing", "great", "fantastic", "outstanding", "wonderful",
    "perfect", "love", "best", "awesome", "superb", "brilliant", "satisfied",
    "happy", "pleased", "recommend", "impressive", "quality", "fast", "quick",
    "helpful", "professional", "durable", "reliable", "easy", "smooth", "good",
    "nice", "beautiful", "efficient", "value", "worth", "incredible", "solid"
}
_NEG_WORDS = {
    "terrible", "awful", "horrible", "worst", "bad", "poor", "disappointed",
    "disappointing", "broken", "damaged", "defective", "useless", "waste",
    "refund", "return", "slow", "delayed", "late", "wrong", "fake", "cheap",
    "misleading", "fraud", "scam", "never", "angry", "frustrated", "issue",
    "problem", "fail", "failed", "failure", "disgusting", "ridiculous", "hate"
}


def _rule_based_sentiment(text: str) -> dict:
    words = re.findall(r"\b\w+\b", text.lower())
    pos = sum(1 for w in words if w in _POS_WORDS)
    neg = sum(1 for w in words if w in _NEG_WORDS)
    total = pos + neg
    if total == 0:
        return {"label": "neutral", "score": 0.55}
    ratio = pos / total
    if ratio >= 0.6:
        return {"label": "positive", "score": round(0.55 + ratio * 0.4, 3)}
    elif ratio <= 0.4:
        return {"label": "negative", "score": round(0.55 + (1 - ratio) * 0.4, 3)}
    return {"label": "neutral", "score": 0.55}


def _rule_based_emotion(text: str) -> dict:
    t = text.lower()
    anger_w = {"angry", "furious", "rage", "terrible", "awful", "horrible", "hate", "disgusting"}
    joy_w = {"amazing", "excellent", "love", "fantastic", "happy", "wonderful", "great", "best"}
    sadness_w = {"sad", "disappointed", "unfortunate", "regret", "unhappy", "poor", "worse"}
    fear_w = {"worried", "concern", "afraid", "issue", "problem", "defect", "broken"}
    surprise_w = {"unexpected", "surprised", "incredible", "unbelievable", "wow", "shocked"}
    words = set(re.findall(r"\b\w+\b", t))
    scores = {
        "anger": len(words & anger_w), "joy": len(words & joy_w),
        "sadness": len(words & sadness_w), "fear": len(words & fear_w),
        "surprise": len(words & surprise_w),
    }
    top = max(scores, key=scores.get)
    if scores[top] == 0:
        top = "neutral"
    total = max(sum(scores.values()), 1)
    return {
        "label": top,
        "score": round(scores.get(top, 0) / total, 3) if top != "neutral" else 0.5,
        "all": {k: round(v / total, 3) for k, v in scores.items()}
    }

# ─── Lazy-loaded model singletons ────────────────────────────────────────────
_sentiment_pipeline = None
_emotion_pipeline = None
_kw_model = None
_topic_model = None
_embedding_model = None


def _get_sentiment_pipeline():
    global _sentiment_pipeline
    if _sentiment_pipeline is None:
        from transformers import pipeline
        print("[NLP] Loading sentiment model...")
        _sentiment_pipeline = pipeline(
            'sentiment-analysis',
            model='distilbert-base-uncased-finetuned-sst-2-english',
            truncation=True,
            max_length=512
        )
    return _sentiment_pipeline


def _get_emotion_pipeline():
    global _emotion_pipeline
    if _emotion_pipeline is None:
        from transformers import pipeline
        print("[NLP] Loading emotion model...")
        _emotion_pipeline = pipeline(
            'text-classification',
            model='j-hartmann/emotion-english-distilroberta-base',
            top_k=None,
            truncation=True,
            max_length=512
        )
    return _emotion_pipeline


def _get_keyword_model():
    global _kw_model
    if _kw_model is None:
        from keybert import KeyBERT
        print("[NLP] Loading KeyBERT model...")
        _kw_model = KeyBERT()
    return _kw_model


def _get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        print("[NLP] Loading embedding model...")
        _embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    return _embedding_model


# ─── Individual analysis functions ───────────────────────────────────────────

def analyze_sentiment(text: str) -> dict:
    """Run sentiment analysis. Returns {'label': 'positive'/'negative', 'score': float}"""
    if not _NLP_AVAILABLE:
        return _rule_based_sentiment(text)
    try:
        pipe = _get_sentiment_pipeline()
        result = pipe(truncate_text(text, 400))[0]
        label = result['label'].lower()
        if label not in ('positive', 'negative'):
            label = 'neutral'
        return {'label': label, 'score': round(result['score'], 4)}
    except Exception as e:
        print(f"[NLP] Sentiment error: {e}")
        return _rule_based_sentiment(text)


def analyze_emotion(text: str) -> dict:
    """Detect dominant emotion. Returns {'label': str, 'score': float, 'all': dict}"""
    if not _NLP_AVAILABLE:
        return _rule_based_emotion(text)
    try:
        pipe = _get_emotion_pipeline()
        results = pipe(truncate_text(text, 400))[0]
        top = max(results, key=lambda x: x['score'])
        all_emotions = {r['label']: round(r['score'], 4) for r in results}
        return {
            'label': top['label'],
            'score': round(top['score'], 4),
            'all': all_emotions
        }
    except Exception as e:
        print(f"[NLP] Emotion error: {e}")
        return _rule_based_emotion(text)


def extract_keywords(text: str, top_n: int = 8) -> list[str]:
    """Extract top keywords using KeyBERT."""
    try:
        model = _get_keyword_model()
        cleaned = clean_text(text)
        if len(cleaned.split()) < 5:
            return []
        keywords = model.extract_keywords(
            cleaned,
            keyphrase_ngram_range=(1, 2),
            stop_words='english',
            top_n=top_n,
            use_maxsum=True,
            nr_candidates=20
        )
        return [kw for kw, _ in keywords]
    except Exception as e:
        print(f"[NLP] Keyword extraction error: {e}")
        return _fallback_keywords(text)


def _fallback_keywords(text: str) -> list[str]:
    """Simple rule-based keyword extraction as fallback."""
    stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
                 'for', 'of', 'with', 'this', 'that', 'it', 'is', 'was', 'are',
                 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did',
                 'i', 'my', 'me', 'we', 'our', 'you', 'your', 'they', 'them',
                 'very', 'really', 'so', 'just', 'also', 'not'}
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    freq = {}
    for w in words:
        if w not in stopwords:
            freq[w] = freq.get(w, 0) + 1
    return sorted(freq, key=freq.get, reverse=True)[:8]


def run_topic_modeling(texts: list[str], num_topics: int = 8) -> list[str]:
    """
    Run BERTopic topic modeling on a corpus of texts.
    Returns list of discovered topic labels.
    """
    if len(texts) < 5:
        return _fallback_topics(texts)

    try:
        from bertopic import BERTopic
        from sentence_transformers import SentenceTransformer

        embedding_model = _get_embedding_model()
        topic_model = BERTopic(
            embedding_model=embedding_model,
            nr_topics=min(num_topics, max(3, len(texts) // 5)),
            verbose=False,
            min_topic_size=2
        )
        topics, _ = topic_model.fit_transform(texts)
        topic_info = topic_model.get_topic_info()

        # Get human-readable topic names
        topic_labels = []
        for _, row in topic_info.iterrows():
            if row['Topic'] == -1:
                continue
            words = topic_model.get_topic(row['Topic'])
            if words:
                label = ' / '.join([w for w, _ in words[:3]])
                topic_labels.append(label)

        return topic_labels[:num_topics] if topic_labels else _fallback_topics(texts)

    except Exception as e:
        print(f"[NLP] BERTopic error: {e}")
        return _fallback_topics(texts)


def _fallback_topics(texts: list[str]) -> list[str]:
    """Rule-based topic detection as fallback."""
    topic_keywords = {
        'Delivery & Shipping': ['delivery', 'shipping', 'arrived', 'late', 'fast', 'slow', 'courier'],
        'Product Quality': ['quality', 'durable', 'material', 'build', 'cheap', 'excellent', 'poor'],
        'Packaging': ['packaging', 'package', 'box', 'wrapped', 'damaged', 'broken'],
        'Customer Support': ['support', 'service', 'customer', 'help', 'response', 'staff', 'team'],
        'Price & Value': ['price', 'value', 'worth', 'expensive', 'cheap', 'money', 'cost'],
        'Product Features': ['feature', 'function', 'works', 'performance', 'design', 'color', 'size'],
        'Refund & Returns': ['refund', 'return', 'exchange', 'replaced', 'money back'],
        'Overall Experience': ['experience', 'recommend', 'satisfied', 'happy', 'disappointed'],
    }

    all_text = ' '.join(texts).lower()
    found = []
    for topic, keywords in topic_keywords.items():
        if any(kw in all_text for kw in keywords):
            found.append(topic)

    return found if found else ['General Feedback']


# ─── Batch analysis pipeline ─────────────────────────────────────────────────

def analyze_review(review_text: str) -> dict:
    """
    Full NLP analysis of a single review.
    Returns dict with sentiment, emotion, keywords.
    """
    cleaned = clean_text(review_text)
    if not cleaned:
        return {
            'sentiment': 'neutral',
            'sentiment_confidence': 0.5,
            'emotion': 'neutral',
            'emotion_confidence': 0.5,
            'keywords': []
        }

    sentiment = analyze_sentiment(cleaned)
    emotion = analyze_emotion(cleaned)
    keywords = extract_keywords(cleaned)

    return {
        'sentiment': sentiment['label'],
        'sentiment_confidence': sentiment['score'],
        'emotion': emotion['label'],
        'emotion_confidence': emotion['score'],
        'keywords': keywords
    }


def analyze_reviews_batch(reviews: list, batch_size: int = 16) -> list[dict]:
    """
    Analyze a batch of reviews efficiently.
    Returns list of analysis result dicts in same order.
    """
    results = []
    texts = [clean_text(r.review_text) for r in reviews]

    # Batch sentiment
    valid_texts = [t if t else "no review" for t in texts]
    sentiment_results = []

    if _NLP_AVAILABLE:
        try:
            pipe = _get_sentiment_pipeline()
            for i in range(0, len(valid_texts), batch_size):
                batch = [truncate_text(t, 400) for t in valid_texts[i:i+batch_size]]
                sentiment_results.extend(pipe(batch))
        except Exception as e:
            print(f"[NLP] Batch sentiment error: {e}. Falling back to rule-based.")
            sentiment_results = []

    if not sentiment_results:
        sentiment_results = [_rule_based_sentiment(t) for t in valid_texts]
        # Normalize to match transformers output format
        sentiment_results = [{'label': r['label'].upper(), 'score': r['score']} for r in sentiment_results]

    # Individual emotion + keyword
    for i, (review, text) in enumerate(zip(reviews, texts)):
        s = sentiment_results[i]
        label = s['label'].lower()
        if label not in ('positive', 'negative'):
            label = 'neutral'

        emotion = analyze_emotion(text) if text else {'label': 'neutral', 'score': 0.5}
        keywords = extract_keywords(text) if text else []

        results.append({
            'review_id': review.id,
            'sentiment': label,
            'sentiment_confidence': round(s['score'], 4),
            'emotion': emotion['label'],
            'emotion_confidence': emotion['score'],
            'keywords': keywords
        })

    # Topic modeling on the full corpus
    valid_corpus = [t for t in texts if len(t.split()) >= 5]
    topics = run_topic_modeling(valid_corpus) if valid_corpus else []

    # Attach topics to each result (shared corpus-level topics)
    for result in results:
        result['topics'] = topics

    return results
