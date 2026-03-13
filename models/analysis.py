from datetime import datetime
from . import db


class AnalysisResult(db.Model):
    __tablename__ = 'analysis_results'

    id = db.Column(db.Integer, primary_key=True)
    review_id = db.Column(db.Integer, db.ForeignKey('reviews.id'), nullable=False, unique=True)
    sentiment = db.Column(db.String(20), nullable=True)       # positive / negative / neutral
    sentiment_confidence = db.Column(db.Float, nullable=True)
    emotion = db.Column(db.String(50), nullable=True)          # anger, joy, sadness, fear, surprise
    emotion_confidence = db.Column(db.Float, nullable=True)
    topics = db.Column(db.Text, nullable=True)                 # JSON string list of topics
    keywords = db.Column(db.Text, nullable=True)               # JSON string list of keywords
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    review = db.relationship('Review', back_populates='analysis')

    def __repr__(self):
        return f'<AnalysisResult review_id={self.review_id} sentiment={self.sentiment}>'
