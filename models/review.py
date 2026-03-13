from datetime import datetime
from . import db


class Review(db.Model):
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    review_text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Float, nullable=True)
    source = db.Column(db.String(50), nullable=False)  # google, amazon, flipkart, survey, manual
    product_name = db.Column(db.String(300), nullable=True)
    reviewer_name = db.Column(db.String(200), nullable=True)
    review_date = db.Column(db.String(100), nullable=True)
    is_analyzed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    user = db.relationship('User', back_populates='reviews')
    analysis = db.relationship('AnalysisResult', back_populates='review',
                                uselist=False, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Review id={self.id} source={self.source}>'


class SurveyData(db.Model):
    __tablename__ = 'survey_data'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    customer_name = db.Column(db.String(200), nullable=True)
    feedback = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Float, nullable=True)
    product_name = db.Column(db.String(300), nullable=True)
    survey_date = db.Column(db.String(100), nullable=True)
    filename = db.Column(db.String(300), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    user = db.relationship('User', back_populates='survey_data')

    def __repr__(self):
        return f'<SurveyData id={self.id}>'
