import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db
from models.business_profile import BusinessProfile
from models.review import SurveyData

profile_bp = Blueprint('profile', __name__)

ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@profile_bp.route('/profile/setup', methods=['GET', 'POST'])
@login_required
def setup():
    profile = current_user.business_profile

    if request.method == 'POST':
        if not profile:
            profile = BusinessProfile(user_id=current_user.id)
            db.session.add(profile)

        profile.google_maps_url = request.form.get('google_maps_url', '').strip() or None
        profile.amazon_url = request.form.get('amazon_url', '').strip() or None
        profile.flipkart_url = request.form.get('flipkart_url', '').strip() or None
        profile.twitter_url = request.form.get('twitter_url', '').strip() or None
        profile.website_url = request.form.get('website_url', '').strip() or None
        profile.support_email = request.form.get('support_email', '').strip() or None

        db.session.commit()
        flash('Business profile saved successfully!', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('profile_setup.html', profile=profile)


@profile_bp.route('/survey/upload', methods=['GET', 'POST'])
@login_required
def upload_survey():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file selected.', 'error')
            return redirect(request.url)

        file = request.files['file']
        if file.filename == '':
            flash('No file selected.', 'error')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            upload_folder = current_app.config['UPLOAD_FOLDER']
            os.makedirs(upload_folder, exist_ok=True)
            filepath = os.path.join(upload_folder, filename)
            file.save(filepath)

            try:
                from services.survey_parser import parse_survey_file
                records = parse_survey_file(filepath)

                count = 0
                for rec in records:
                    survey = SurveyData(
                        user_id=current_user.id,
                        customer_name=rec.get('customer_name', 'Anonymous'),
                        feedback=rec['feedback'],
                        rating=rec.get('rating'),
                        product_name=rec.get('product_name', ''),
                        survey_date=rec.get('survey_date', ''),
                        filename=rec.get('filename', filename)
                    )
                    db.session.add(survey)
                    count += 1

                db.session.commit()
                flash(f'Successfully imported {count} survey responses!', 'success')
                return redirect(url_for('dashboard.index'))

            except Exception as e:
                flash(f'Error parsing file: {str(e)}', 'error')
                return redirect(request.url)
        else:
            flash('Invalid file type. Please upload a CSV or Excel file.', 'error')

    return render_template('survey_upload.html')
