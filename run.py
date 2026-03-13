#!/usr/bin/env python
"""
InsightFlow AI – Application Launcher
Run this instead of app.py for a friendlier startup experience.

Usage:
    python run.py              # Start server (port 5000)
    python run.py --port 8080  # Custom port
    python run.py --seed       # Seed demo data then start
    python run.py --seed-only  # Seed demo data without starting server
"""

import sys
import os
import argparse

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check_dependencies():
    """Check that required packages are installed."""
    required = {
        'flask': 'Flask',
        'flask_login': 'Flask-Login',
        'flask_sqlalchemy': 'Flask-SQLAlchemy',
        'sqlalchemy': 'SQLAlchemy',
        'werkzeug': 'Werkzeug',
        'requests': 'requests',
        'bs4': 'beautifulsoup4',
        'pandas': 'pandas',
    }
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(package)

    if missing:
        print("❌ Missing required packages. Please install them:")
        print(f"\n   pip install {' '.join(missing)}\n")
        print("Or install everything at once:")
        print("   pip install -r requirements.txt\n")
        sys.exit(1)

    # Optional heavy deps warning
    heavy = {'transformers': 'transformers', 'torch': 'torch', 'bertopic': 'bertopic', 'keybert': 'keybert'}
    missing_heavy = []
    for module, package in heavy.items():
        try:
            __import__(module)
        except ImportError:
            missing_heavy.append(package)

    if missing_heavy:
        print(f"⚠️  NLP packages not installed: {', '.join(missing_heavy)}")
        print("   NLP analysis will use rule-based fallbacks until installed.")
        print("   Install with: pip install -r requirements.txt\n")


def print_banner():
    print("""
╔══════════════════════════════════════════════════════╗
║           InsightFlow AI  —  v1.0                    ║
║     Business Review Intelligence Platform            ║
╚══════════════════════════════════════════════════════╝
""")


def main():
    parser = argparse.ArgumentParser(description='InsightFlow AI Server')
    parser.add_argument('--port', type=int, default=5000, help='Port number (default: 5000)')
    parser.add_argument('--host', default='0.0.0.0', help='Host (default: 0.0.0.0)')
    parser.add_argument('--seed', action='store_true', help='Seed demo data before starting')
    parser.add_argument('--seed-only', action='store_true', help='Seed demo data and exit')
    parser.add_argument('--prod', action='store_true', help='Run in production mode (no debug)')
    args = parser.parse_args()

    print_banner()
    print("🔍 Checking dependencies…")
    check_dependencies()
    print("✅ Dependencies OK\n")

    config_name = 'production' if args.prod else 'development'
    from app import create_app
    app = create_app(config_name)

    if args.seed or args.seed_only:
        print("🌱 Seeding demo data…")
        with app.app_context():
            # Import and run seeder inline
            from models import db
            from models.user import User
            from models.business_profile import BusinessProfile
            from models.review import Review
            import random
            from datetime import datetime, timedelta

            DEMO_EMAIL = "demo@insightflow.ai"
            existing = User.query.filter_by(email=DEMO_EMAIL).first()
            if existing:
                print(f"   Demo user already exists. Skipping seed.")
            else:
                user = User(business_name="TechGadgets Pro", business_category="E-Commerce",
                            owner_name="Demo User", email=DEMO_EMAIL)
                user.set_password("demo1234")
                db.session.add(user)
                db.session.flush()

                profile = BusinessProfile(
                    user_id=user.id,
                    google_maps_url="https://www.google.com/maps/place/TechGadgets+Pro/",
                    amazon_url="https://www.amazon.com/dp/B08N5WRWNW"
                )
                db.session.add(profile)

                sample_reviews = [
                    ("Outstanding product quality! Highly recommend.", 5, "google"),
                    ("Delivery was fast and packaging was excellent.", 5, "google"),
                    ("Arrived damaged. Customer service was slow to respond.", 1, "google"),
                    ("Good product but delivery took longer than expected.", 3, "amazon"),
                    ("Best purchase this year! Exceeded all expectations.", 5, "amazon"),
                    ("Stopped working after one week. Poor quality.", 1, "amazon"),
                    ("Decent quality, fair price. Would buy again.", 4, "amazon"),
                    ("Customer support was very helpful with my issue.", 5, "google"),
                    ("Packaging needs major improvement, product arrived crushed.", 2, "amazon"),
                    ("Incredible durability. Still looks new after 6 months.", 5, "amazon"),
                ]
                for text, rating, source in sample_reviews:
                    r = Review(user_id=user.id, review_text=text, rating=float(rating),
                               source=source, reviewer_name="Reviewer",
                               review_date=(datetime.now() - timedelta(days=random.randint(1, 90))).strftime('%B %d, %Y'),
                               product_name="TechGadgets Pro X1")
                    db.session.add(r)
                db.session.commit()
                print(f"   ✅ Demo account created: demo@insightflow.ai / demo1234")

        if args.seed_only:
            print("\nSeeding complete. Exiting.")
            return

    print(f"🚀 Starting InsightFlow AI on http://localhost:{args.port}")
    print(f"   Mode: {'production' if args.prod else 'development'}")
    print(f"   Press Ctrl+C to stop\n")

    app.run(
        host=args.host,
        port=args.port,
        debug=not args.prod
    )


if __name__ == '__main__':
    main()
