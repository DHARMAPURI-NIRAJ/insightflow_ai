import json
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models.insight import Insight
from models.review import Review

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    latest_insight = Insight.query.filter_by(
        user_id=current_user.id
    ).order_by(Insight.created_at.desc()).first()

    total_reviews = Review.query.filter_by(user_id=current_user.id).count()

    sources = {}
    for r in Review.query.filter_by(user_id=current_user.id).all():
        sources[r.source] = sources.get(r.source, 0) + 1

    insight_data = None
    if latest_insight:
        insight_data = {
            'overall_score': latest_insight.overall_sentiment_score,
            'positive_pct': latest_insight.positive_percent,
            'negative_pct': latest_insight.negative_percent,
            'neutral_pct': latest_insight.neutral_percent,
            'summary': latest_insight.summary,
            'pain_points': json.loads(latest_insight.pain_points or '[]'),
            'strengths': json.loads(latest_insight.strengths or '[]'),
            'recommendations': json.loads(latest_insight.recommendations or '[]'),
            'top_keywords': json.loads(latest_insight.top_keywords or '[]'),
            'top_topics': json.loads(latest_insight.top_topics or '[]'),
            'emotion_breakdown': json.loads(latest_insight.emotion_breakdown or '{}'),
            'rating_distribution': json.loads(latest_insight.rating_distribution or '{}'),
            'review_trend': json.loads(latest_insight.review_trend or '[]'),
            'total_analyzed': latest_insight.total_reviews_analyzed,
            'analyzed_at': latest_insight.created_at.strftime('%B %d, %Y at %H:%M'),
        }

    profile = current_user.business_profile

    return render_template(
        'dashboard.html',
        insight=insight_data,
        total_reviews=total_reviews,
        sources=sources,
        profile=profile,
        user=current_user
    )


@dashboard_bp.route('/insights')
@login_required
def insights():
    all_insights = Insight.query.filter_by(
        user_id=current_user.id
    ).order_by(Insight.created_at.desc()).limit(10).all()

    return render_template('insights.html', insights=all_insights)
