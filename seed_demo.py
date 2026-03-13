#!/usr/bin/env python
"""
InsightFlow AI – Demo Data Seeder
Run this after starting the app to populate a demo account with realistic data.

Usage:
    python seed_demo.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db
from models.user import User
from models.business_profile import BusinessProfile
from models.review import Review

DEMO_EMAIL = "demo@insightflow.ai"
DEMO_PASSWORD = "demo1234"

DEMO_REVIEWS = [
    # Google reviews
    ("The product quality is absolutely outstanding. I've been using it for 3 months and it still works perfectly.", 5, "google", "Sarah K."),
    ("Delivery was incredibly fast! Arrived within 2 days and packaging was excellent.", 5, "google", "Raj P."),
    ("Very disappointed with my purchase. The item arrived damaged and customer service took 2 weeks to respond.", 1, "google", "John M."),
    ("Good product overall but the delivery was much slower than advertised. Took 10 days instead of 3.", 3, "google", "Emma W."),
    ("Amazing experience from start to finish. The quality exceeded my expectations completely.", 5, "google", "Priya S."),
    ("The product stopped working after just one week. Terrible quality for the price.", 1, "google", "David L."),
    ("Solid product, decent packaging. Nothing spectacular but reliable and functional.", 3, "google", "Chris T."),
    ("Customer support was incredibly helpful when I had an issue. They resolved it within hours!", 5, "google", "Lisa N."),
    ("Packaging was a disaster. Box arrived crushed, product barely survived. Needs serious improvement.", 2, "google", "Mike B."),
    ("Best purchase I've made this year! The durability is impressive and it looks exactly like the pictures.", 5, "google", "Ananya R."),
    ("Returned item immediately. Completely different from what was advertised. Very misleading description.", 1, "google", "Tom H."),
    ("Great value for money. Works as expected and shipping was on time.", 4, "google", "Nina V."),
    ("The color was slightly different from photos but the quality is great. Happy overall.", 4, "google", "Alex C."),
    ("Delivery delay of one week with no notification. Product is fine but communication was poor.", 2, "google", "Ravi M."),
    ("I've ordered from them three times now. Consistent quality and always on time.", 5, "google", "Fatima A."),

    # Amazon reviews
    ("This product is worth every penny. Build quality is exceptional and features work flawlessly.", 5, "amazon", "CustomerA1"),
    ("The product looks cheap and plastic-y. For this price I expected much better materials.", 2, "amazon", "Verified Buyer"),
    ("Fast shipping, well packaged, product works great. Will definitely order again.", 5, "amazon", "John S."),
    ("Instructions were completely unclear. Took 2 hours to figure out basic setup.", 2, "amazon", "M. Patel"),
    ("Fantastic! Far exceeded my expectations. The design is beautiful and it's very durable.", 5, "amazon", "Sarah L."),
    ("Average product. Does the job but nothing special about it. Mediocre quality.", 3, "amazon", "Bob K."),
    ("DO NOT BUY. Broke after 3 days. Company refused to give refund. Absolutely disgraceful.", 1, "amazon", "Angry Buyer"),
    ("Pretty good overall. Minor issue with one component but customer service helped quickly.", 4, "amazon", "Emma T."),
    ("Excellent value for money. Very pleased with the quality and quick delivery.", 5, "amazon", "David R."),
    ("Stopped working after 2 weeks. Really poor quality control. Expected better.", 1, "amazon", "Priya M."),
    ("Incredible product at an amazing price point. Highly recommend to anyone looking for quality.", 5, "amazon", "Chris W."),
    ("The product is okay but the delivery service was terrible. Package sat in warehouse for a week.", 3, "amazon", "James O."),
    ("Great design, easy to use, and excellent performance. My whole family loves it.", 5, "amazon", "Lucy B."),
    ("Refund process was a nightmare. Three weeks and still waiting. Customer support unresponsive.", 1, "amazon", "Unhappy C."),
    ("Really happy with this purchase. Solid quality and arrived well ahead of schedule.", 5, "amazon", "Karen F."),
    ("The packaging is beautiful! Product arrived in perfect condition and works amazingly well.", 5, "amazon", "Sam D."),
    ("Product quality is inconsistent. Some parts feel premium, others feel very cheap.", 2, "amazon", "Tech Reviewer"),
    ("Great product but the assembly instructions have errors. Took extra time to figure out.", 3, "amazon", "DIY Fan"),
    ("Outstanding durability. I've used this daily for 6 months and it still looks brand new.", 5, "amazon", "Long User"),
    ("Price has gone up 40% since my last purchase but quality has stayed the same. Not worth it now.", 2, "amazon", "Returning Cust."),
]


def seed():
    app = create_app('development')
    with app.app_context():
        # Check if demo user already exists
        existing = User.query.filter_by(email=DEMO_EMAIL).first()
        if existing:
            print(f"Demo user already exists (id={existing.id}). Skipping seed.")
            print(f"Login: {DEMO_EMAIL} / {DEMO_PASSWORD}")
            return

        # Create demo user
        user = User(
            business_name="TechGadgets Pro",
            business_category="E-Commerce",
            owner_name="Demo User",
            email=DEMO_EMAIL
        )
        user.set_password(DEMO_PASSWORD)
        db.session.add(user)
        db.session.flush()

        # Create business profile
        profile = BusinessProfile(
            user_id=user.id,
            google_maps_url="https://www.google.com/maps/place/TechGadgets+Pro/",
            amazon_url="https://www.amazon.com/dp/B08N5WRWNW",
            website_url="https://techgadgetspro.example.com",
            support_email="support@techgadgetspro.example.com"
        )
        db.session.add(profile)

        # Add reviews
        from datetime import datetime, timedelta
        import random
        for i, (text, rating, source, reviewer) in enumerate(DEMO_REVIEWS):
            days_ago = random.randint(1, 120)
            r = Review(
                user_id=user.id,
                review_text=text,
                rating=float(rating),
                source=source,
                reviewer_name=reviewer,
                review_date=(datetime.now() - timedelta(days=days_ago)).strftime('%B %d, %Y'),
                product_name="TechGadgets Pro X1" if source == "amazon" else "TechGadgets Pro"
            )
            db.session.add(r)

        db.session.commit()
        print(f"✅ Demo data seeded successfully!")
        print(f"   User: {DEMO_EMAIL}")
        print(f"   Password: {DEMO_PASSWORD}")
        print(f"   Reviews added: {len(DEMO_REVIEWS)}")
        print(f"\nNow open http://localhost:5000 and click 'Generate Business Insights'")


if __name__ == '__main__':
    seed()
