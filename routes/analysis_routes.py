import json
from flask import Blueprint, jsonify, current_app
from flask_login import login_required, current_user
from models import db
from models.review import Review
from models.analysis import AnalysisResult
from models.insight import Insight
from models.business_profile import BusinessProfile

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/api/collect-reviews', methods=['POST'])
@login_required
def collect_reviews():
    """Trigger review collection from Google and Amazon."""
    profile = current_user.business_profile
    if not profile:
        return jsonify({'success': False, 'error': 'No business profile configured.'}), 400

    collected = {'google': 0, 'amazon': 0, 'errors': []}

    # Google Reviews
    if profile.google_maps_url:
        try:
            from services.google_reviews_scraper import fetch_google_reviews
            reviews = fetch_google_reviews(profile.google_maps_url, max_reviews=50)
            for rev in reviews:
                if not rev.get('review_text'):
                    continue
                r = Review(
                    user_id=current_user.id,
                    review_text=rev['review_text'],
                    rating=rev.get('rating'),
                    source='google',
                    reviewer_name=rev.get('reviewer_name', 'Anonymous'),
                    review_date=rev.get('date', ''),
                    product_name=rev.get('product_name', current_user.business_name)
                )
                db.session.add(r)
                collected['google'] += 1
            db.session.commit()
        except Exception as e:
            collected['errors'].append(f'Google: {str(e)}')

    # Amazon Reviews
    if profile.amazon_url:
        try:
            from services.amazon_reviews_scraper import fetch_amazon_reviews
            reviews = fetch_amazon_reviews(profile.amazon_url, max_pages=3)
            for rev in reviews:
                if not rev.get('review_text'):
                    continue
                r = Review(
                    user_id=current_user.id,
                    review_text=rev['review_text'],
                    rating=rev.get('rating'),
                    source='amazon',
                    reviewer_name=rev.get('reviewer_name', 'Anonymous'),
                    review_date=rev.get('date', ''),
                    product_name=rev.get('product_name', '')
                )
                db.session.add(r)
                collected['amazon'] += 1
            db.session.commit()
        except Exception as e:
            collected['errors'].append(f'Amazon: {str(e)}')

    return jsonify({
        'success': True,
        'collected': collected,
        'total': collected['google'] + collected['amazon']
    })


@analysis_bp.route('/api/run-analysis', methods=['POST'])
@login_required
def run_analysis():
    """Run NLP analysis on unanalyzed reviews."""
    unanalyzed = Review.query.filter_by(
        user_id=current_user.id, is_analyzed=False
    ).all()

    if not unanalyzed:
        return jsonify({'success': True, 'analyzed': 0, 'message': 'No new reviews to analyze.'})

    try:
        from services.nlp_pipeline import analyze_reviews_batch
        results = analyze_reviews_batch(unanalyzed)

        for result in results:
            ar = AnalysisResult(
                review_id=result['review_id'],
                sentiment=result['sentiment'],
                sentiment_confidence=result['sentiment_confidence'],
                emotion=result['emotion'],
                emotion_confidence=result['emotion_confidence'],
                keywords=json.dumps(result.get('keywords', [])),
                topics=json.dumps(result.get('topics', []))
            )
            db.session.add(ar)

            # Mark review as analyzed
            rev = db.session.get(Review, result['review_id'])
            if rev:
                rev.is_analyzed = True

        db.session.commit()
        return jsonify({'success': True, 'analyzed': len(results)})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@analysis_bp.route('/api/generate-insights', methods=['POST'])
@login_required
def generate_insights():
    """Generate business insights from analyzed reviews."""
    reviews = Review.query.filter_by(user_id=current_user.id).all()
    analysis_results = AnalysisResult.query.join(Review).filter(
        Review.user_id == current_user.id
    ).all()

    if not reviews:
        return jsonify({'success': False, 'error': 'No reviews found. Collect reviews first.'}), 400

    try:
        from services.insight_engine import generate_insights as gen_insights
        insight_data = gen_insights(current_user.id, reviews, analysis_results)

        insight = Insight(**insight_data)
        db.session.add(insight)
        db.session.commit()

        return jsonify({'success': True, 'insight_id': insight.id})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@analysis_bp.route('/api/full-pipeline', methods=['POST'])
@login_required
def full_pipeline():
    """Run full pipeline: collect → analyze → insights."""
    steps = []

    # Step 1: Collect
    from flask import current_app
    with current_app.test_request_context():
        pass

    profile = current_user.business_profile
    if not profile:
        return jsonify({'success': False, 'error': 'No business profile configured.'}), 400

    collected_total = 0

    if profile.google_maps_url:
        try:
            from services.google_reviews_scraper import fetch_google_reviews
            reviews = fetch_google_reviews(profile.google_maps_url, max_reviews=40)
            for rev in reviews:
                if not rev.get('review_text'):
                    continue
                r = Review(
                    user_id=current_user.id,
                    review_text=rev['review_text'],
                    rating=rev.get('rating'),
                    source='google',
                    reviewer_name=rev.get('reviewer_name', 'Anonymous'),
                    review_date=rev.get('date', ''),
                    product_name=rev.get('product_name', current_user.business_name)
                )
                db.session.add(r)
                collected_total += 1
            db.session.commit()
            steps.append(f'✅ Collected {collected_total} Google reviews')
        except Exception as e:
            steps.append(f'⚠️ Google collection error: {str(e)[:100]}')

    amazon_count = 0
    if profile.amazon_url:
        try:
            from services.amazon_reviews_scraper import fetch_amazon_reviews
            reviews = fetch_amazon_reviews(profile.amazon_url, max_pages=3)
            for rev in reviews:
                if not rev.get('review_text'):
                    continue
                r = Review(
                    user_id=current_user.id,
                    review_text=rev['review_text'],
                    rating=rev.get('rating'),
                    source='amazon',
                    reviewer_name=rev.get('reviewer_name', 'Anonymous'),
                    review_date=rev.get('date', ''),
                    product_name=rev.get('product_name', '')
                )
                db.session.add(r)
                amazon_count += 1
            db.session.commit()
            steps.append(f'✅ Collected {amazon_count} Amazon reviews')
        except Exception as e:
            steps.append(f'⚠️ Amazon collection error: {str(e)[:100]}')

    # Step 2: Analyze
    unanalyzed = Review.query.filter_by(user_id=current_user.id, is_analyzed=False).all()
    if unanalyzed:
        try:
            from services.nlp_pipeline import analyze_reviews_batch
            results = analyze_reviews_batch(unanalyzed)
            for result in results:
                ar = AnalysisResult(
                    review_id=result['review_id'],
                    sentiment=result['sentiment'],
                    sentiment_confidence=result['sentiment_confidence'],
                    emotion=result['emotion'],
                    emotion_confidence=result['emotion_confidence'],
                    keywords=json.dumps(result.get('keywords', [])),
                    topics=json.dumps(result.get('topics', []))
                )
                db.session.add(ar)
                rev = db.session.get(Review, result['review_id'])
                if rev:
                    rev.is_analyzed = True
            db.session.commit()
            steps.append(f'✅ Analyzed {len(results)} reviews with NLP')
        except Exception as e:
            steps.append(f'⚠️ NLP analysis error: {str(e)[:100]}')

    # Step 3: Insights
    all_reviews = Review.query.filter_by(user_id=current_user.id).all()
    all_analysis = AnalysisResult.query.join(Review).filter(Review.user_id == current_user.id).all()

    try:
        from services.insight_engine import generate_insights as gen_insights
        insight_data = gen_insights(current_user.id, all_reviews, all_analysis)
        insight = Insight(**insight_data)
        db.session.add(insight)
        db.session.commit()
        steps.append(f'✅ Generated business insights (score: {insight_data["overall_sentiment_score"]}%)')
    except Exception as e:
        steps.append(f'⚠️ Insight generation error: {str(e)[:100]}')

    return jsonify({'success': True, 'steps': steps})


@analysis_bp.route('/api/dashboard-data')
@login_required
def dashboard_data():
    """Return all dashboard chart data as JSON."""
    latest_insight = Insight.query.filter_by(
        user_id=current_user.id
    ).order_by(Insight.created_at.desc()).first()

    reviews = Review.query.filter_by(user_id=current_user.id).all()
    total_reviews = len(reviews)

    sources = {}
    for r in reviews:
        sources[r.source] = sources.get(r.source, 0) + 1

    if latest_insight:
        return jsonify({
            'has_data': True,
            'total_reviews': total_reviews,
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
            'sources': sources,
            'analyzed_at': latest_insight.created_at.strftime('%B %d, %Y at %H:%M'),
        })

    return jsonify({
        'has_data': False,
        'total_reviews': total_reviews,
        'sources': sources
    })
