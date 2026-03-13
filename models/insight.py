from datetime import datetime
from . import db


class Insight(db.Model):
    __tablename__ = 'insights'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    overall_sentiment_score = db.Column(db.Float, nullable=True)
    positive_percent = db.Column(db.Float, nullable=True)
    negative_percent = db.Column(db.Float, nullable=True)
    neutral_percent = db.Column(db.Float, nullable=True)
    total_reviews_analyzed = db.Column(db.Integer, default=0)
    summary = db.Column(db.Text, nullable=True)
    pain_points = db.Column(db.Text, nullable=True)       # JSON list
    strengths = db.Column(db.Text, nullable=True)          # JSON list
    recommendations = db.Column(db.Text, nullable=True)    # JSON list
    top_keywords = db.Column(db.Text, nullable=True)       # JSON list
    top_topics = db.Column(db.Text, nullable=True)         # JSON list
    emotion_breakdown = db.Column(db.Text, nullable=True)  # JSON dict
    rating_distribution = db.Column(db.Text, nullable=True)# JSON dict
    review_trend = db.Column(db.Text, nullable=True)       # JSON list
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    user = db.relationship('User', back_populates='insights')

    def __repr__(self):
        return f'<Insight id={self.id} user_id={self.user_id}>'
