"""
InsightFlow AI – Insight Generation Engine
Aggregates NLP analysis results into actionable business insights.
"""

import json
from collections import Counter, defaultdict
from datetime import datetime


def generate_insights(user_id: int, reviews: list, analysis_results: list) -> dict:
    """
    Generate comprehensive business insights from reviews and NLP results.

    Args:
        user_id: User ID
        reviews: List of Review model instances
        analysis_results: List of AnalysisResult model instances

    Returns:
        dict with all insight fields ready to store in Insight model
    """
    if not reviews or not analysis_results:
        return _empty_insight(user_id)

    # ── Sentiment breakdown ────────────────────────────────────────────────
    sentiments = [a.sentiment for a in analysis_results if a.sentiment]
    total = len(sentiments)
    pos = sentiments.count('positive')
    neg = sentiments.count('negative')
    neu = total - pos - neg

    positive_pct = round((pos / total) * 100, 1) if total else 0
    negative_pct = round((neg / total) * 100, 1) if total else 0
    neutral_pct = round((neu / total) * 100, 1) if total else 0
    overall_score = round((pos * 1.0 + neu * 0.5) / total * 100, 1) if total else 50

    # ── Emotions breakdown ────────────────────────────────────────────────
    emotions = [a.emotion for a in analysis_results if a.emotion]
    emotion_counts = Counter(emotions)
    emotion_breakdown = {e: round(c / total * 100, 1) for e, c in emotion_counts.items()}

    # ── Keywords aggregation ──────────────────────────────────────────────
    all_keywords = []
    for a in analysis_results:
        if a.keywords:
            try:
                kws = json.loads(a.keywords)
                all_keywords.extend(kws)
            except Exception:
                pass

    keyword_freq = Counter(all_keywords)
    top_keywords = [kw for kw, _ in keyword_freq.most_common(15)]

    # ── Topics ────────────────────────────────────────────────────────────
    all_topics = []
    for a in analysis_results:
        if a.topics:
            try:
                topics = json.loads(a.topics)
                all_topics.extend(topics)
            except Exception:
                pass
    top_topics = list(dict.fromkeys(all_topics))[:10]  # Unique, preserving order

    # ── Rating distribution ───────────────────────────────────────────────
    rating_dist = defaultdict(int)
    for r in reviews:
        if r.rating is not None:
            bucket = str(int(round(r.rating)))
            rating_dist[bucket] += 1
    rating_distribution = dict(rating_dist)

    # ── Review trend (by month) ───────────────────────────────────────────
    trend = _compute_review_trend(reviews)

    # ── Pain points (from negative reviews) ──────────────────────────────
    neg_reviews = [
        r for r, a in zip(reviews, analysis_results)
        if a.sentiment == 'negative'
    ]
    neg_keywords = []
    for a in analysis_results:
        if a.sentiment == 'negative' and a.keywords:
            try:
                neg_keywords.extend(json.loads(a.keywords))
            except Exception:
                pass

    pain_point_freq = Counter(neg_keywords)
    pain_points = _generate_pain_points(pain_point_freq, neg_reviews)

    # ── Strengths (from positive reviews) ────────────────────────────────
    pos_keywords = []
    for a in analysis_results:
        if a.sentiment == 'positive' and a.keywords:
            try:
                pos_keywords.extend(json.loads(a.keywords))
            except Exception:
                pass

    strength_freq = Counter(pos_keywords)
    strengths = _generate_strengths(strength_freq)

    # ── Recommendations ───────────────────────────────────────────────────
    recommendations = _generate_recommendations(
        pain_points, strengths, positive_pct, negative_pct,
        emotion_breakdown, top_topics
    )

    # ── Summary ───────────────────────────────────────────────────────────
    summary = _generate_summary(
        total, positive_pct, negative_pct, overall_score,
        pain_points, strengths, top_topics
    )

    return {
        'user_id': user_id,
        'overall_sentiment_score': overall_score,
        'positive_percent': positive_pct,
        'negative_percent': negative_pct,
        'neutral_percent': neutral_pct,
        'total_reviews_analyzed': total,
        'summary': summary,
        'pain_points': json.dumps(pain_points),
        'strengths': json.dumps(strengths),
        'recommendations': json.dumps(recommendations),
        'top_keywords': json.dumps(top_keywords),
        'top_topics': json.dumps(top_topics),
        'emotion_breakdown': json.dumps(emotion_breakdown),
        'rating_distribution': json.dumps(rating_distribution),
        'review_trend': json.dumps(trend),
    }


def _generate_pain_points(keyword_freq: Counter, neg_reviews: list) -> list[str]:
    """Generate human-readable pain point statements."""
    topic_map = {
        'delivery': 'Customers frequently report delivery delays and shipping issues.',
        'shipping': 'Slow shipping speed is a recurring complaint.',
        'packaging': 'Many customers are dissatisfied with packaging quality.',
        'package': 'Packaging damage during transit is a significant issue.',
        'quality': 'Product quality does not consistently meet customer expectations.',
        'broken': 'Products arriving broken or defective is a major concern.',
        'damaged': 'Items arrive damaged, leading to frustration and returns.',
        'support': 'Customer support responsiveness needs improvement.',
        'service': 'Service quality is not meeting customer expectations.',
        'refund': 'Refund and return processes are causing customer dissatisfaction.',
        'return': 'Return process is seen as complicated or slow.',
        'price': 'Customers feel the pricing does not match product quality.',
        'cheap': 'Product materials are perceived as cheap or low quality.',
        'slow': 'Slow response times and delivery are common complaints.',
        'wrong': 'Incorrect items being sent is a frequent issue.',
        'misleading': 'Product descriptions are considered misleading by customers.',
    }

    found_points = []
    for kw, count in keyword_freq.most_common(20):
        for key, statement in topic_map.items():
            if key in kw.lower() and statement not in found_points:
                found_points.append(statement)
                break

    if not found_points and neg_reviews:
        found_points.append("Customers express dissatisfaction with their overall experience.")

    # Always add general insight if many negatives
    if len(neg_reviews) > 5 and len(found_points) < 2:
        found_points.append("Recurring negative feedback indicates systemic quality or service issues.")

    return found_points[:6]


def _generate_strengths(keyword_freq: Counter) -> list[str]:
    """Generate strength statements from positive keywords."""
    strength_map = {
        'quality': 'Product quality is consistently praised by customers.',
        'durable': 'Durability and build quality receive strong positive feedback.',
        'fast': 'Fast delivery speed is highly appreciated by customers.',
        'quick': 'Quick shipping and fast fulfillment are frequently praised.',
        'excellent': 'Customers frequently describe their experience as excellent.',
        'amazing': 'The product/service is described as amazing by many customers.',
        'great': 'Overall customer satisfaction scores are very high.',
        'recommend': 'High rate of customer recommendations indicates strong loyalty.',
        'value': 'Customers appreciate the value for money offered.',
        'support': 'Customer support is frequently praised for being helpful.',
        'helpful': 'Staff and support team are seen as helpful and responsive.',
        'easy': 'Ease of use and simplicity are considered major strengths.',
        'design': 'Product design and aesthetics receive strong approval.',
        'packaging': 'Premium packaging experience is appreciated by customers.',
        'reliable': 'Product reliability and consistency are core strengths.',
    }

    found_strengths = []
    for kw, count in keyword_freq.most_common(20):
        for key, statement in strength_map.items():
            if key in kw.lower() and statement not in found_strengths:
                found_strengths.append(statement)
                break

    if not found_strengths:
        found_strengths.append("Customers report positive overall satisfaction with the product/service.")

    return found_strengths[:6]


def _generate_recommendations(pain_points, strengths, pos_pct, neg_pct,
                               emotion_breakdown, topics) -> list[str]:
    """Generate actionable business recommendations."""
    recommendations = []

    # Based on pain points
    pain_text = ' '.join(pain_points).lower()

    if 'delivery' in pain_text or 'shipping' in pain_text:
        recommendations.append("⚡ Partner with faster logistics providers to reduce delivery times.")
    if 'packaging' in pain_text:
        recommendations.append("📦 Invest in better packaging materials to prevent transit damage.")
    if 'quality' in pain_text or 'defective' in pain_text or 'broken' in pain_text:
        recommendations.append("🔍 Strengthen quality control processes before shipment.")
    if 'support' in pain_text or 'service' in pain_text:
        recommendations.append("🤝 Expand customer support capacity and reduce response time targets.")
    if 'refund' in pain_text or 'return' in pain_text:
        recommendations.append("↩️ Simplify the return and refund process to improve customer trust.")
    if 'price' in pain_text or 'value' in pain_text:
        recommendations.append("💰 Review pricing strategy to better align with perceived product value.")
    if 'misleading' in pain_text or 'wrong' in pain_text:
        recommendations.append("📝 Update product descriptions and images to accurately represent the product.")

    # Based on sentiment scores
    if neg_pct > 40:
        recommendations.append("🚨 Urgently investigate root causes of high negative sentiment.")
    if pos_pct > 70:
        recommendations.append("⭐ Leverage strong positive feedback for marketing and social proof.")

    # Based on emotions
    anger_pct = emotion_breakdown.get('anger', 0)
    if anger_pct > 20:
        recommendations.append("😤 Address the sources of customer anger through targeted service improvements.")

    joy_pct = emotion_breakdown.get('joy', 0)
    if joy_pct > 40:
        recommendations.append("🎉 Channel customer joy into referral programs and user-generated content.")

    # Topic-based
    topic_text = ' '.join(topics).lower()
    if 'support' in topic_text:
        recommendations.append("📞 Implement proactive customer support outreach for at-risk customers.")

    # Default recommendations
    if not recommendations:
        recommendations = [
            "📊 Regularly monitor and respond to customer reviews across all platforms.",
            "🔄 Implement a feedback loop to continuously improve based on customer insights.",
            "⭐ Encourage satisfied customers to leave reviews to boost overall rating.",
        ]

    # Always add
    recommendations.append("📈 Set up monthly review analytics reviews to track improvement over time.")

    return list(dict.fromkeys(recommendations))[:8]  # Deduplicate


def _generate_summary(total, pos_pct, neg_pct, score, pain_points, strengths, topics) -> str:
    """Generate a natural language summary of insights."""
    sentiment_desc = "positive" if score >= 65 else "mixed" if score >= 45 else "predominantly negative"

    summary_parts = [
        f"Analysis of {total} customer reviews reveals a {sentiment_desc} overall sentiment "
        f"with a satisfaction score of {score}%.",
        f"{pos_pct}% of reviews are positive and {neg_pct}% are negative.",
    ]

    if strengths:
        summary_parts.append(f"Key strengths identified: {strengths[0]}")

    if pain_points:
        summary_parts.append(f"Primary area of concern: {pain_points[0]}")

    if topics:
        summary_parts.append(f"Most discussed topics include: {', '.join(topics[:3])}.")

    return " ".join(summary_parts)


def _compute_review_trend(reviews: list) -> list[dict]:
    """Compute monthly review trend."""
    from collections import defaultdict
    monthly = defaultdict(int)

    for r in reviews:
        try:
            date_str = r.review_date or str(r.created_at)
            # Try to parse various date formats
            for fmt in ['%B %d, %Y', '%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y']:
                try:
                    dt = datetime.strptime(date_str[:20], fmt)
                    key = dt.strftime('%Y-%m')
                    monthly[key] += 1
                    break
                except ValueError:
                    continue
        except Exception:
            key = r.created_at.strftime('%Y-%m') if r.created_at else 'unknown'
            monthly[key] += 1

    sorted_trend = sorted(monthly.items())
    return [{'month': k, 'count': v} for k, v in sorted_trend[-12:]]


def _empty_insight(user_id: int) -> dict:
    return {
        'user_id': user_id,
        'overall_sentiment_score': 0,
        'positive_percent': 0,
        'negative_percent': 0,
        'neutral_percent': 0,
        'total_reviews_analyzed': 0,
        'summary': 'No reviews available for analysis yet. Connect your review sources and generate insights.',
        'pain_points': json.dumps([]),
        'strengths': json.dumps([]),
        'recommendations': json.dumps(["Collect more reviews to generate meaningful insights."]),
        'top_keywords': json.dumps([]),
        'top_topics': json.dumps([]),
        'emotion_breakdown': json.dumps({}),
        'rating_distribution': json.dumps({}),
        'review_trend': json.dumps([]),
    }
