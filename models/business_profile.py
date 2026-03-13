from datetime import datetime
from . import db


class BusinessProfile(db.Model):
    __tablename__ = 'business_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    google_maps_url = db.Column(db.Text, nullable=True)
    amazon_url = db.Column(db.Text, nullable=True)
    flipkart_url = db.Column(db.Text, nullable=True)
    twitter_url = db.Column(db.Text, nullable=True)
    website_url = db.Column(db.Text, nullable=True)
    support_email = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    user = db.relationship('User', back_populates='business_profile')

    def __repr__(self):
        return f'<BusinessProfile user_id={self.user_id}>'
