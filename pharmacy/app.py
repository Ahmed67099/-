import os
from flask import Flask, render_template, flash, redirect, url_for
from models import db, Medication, Sale, SaleItem, Category, Supplier, Customer, Prescription
from datetime import datetime, date, timedelta
from sqlalchemy import func

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'pharmacy-secret-key-2024-arabic'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pharmacy.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # Register blueprints
    from routes.inventory import inventory_bp
    from routes.sales import sales_bp
    from routes.prescriptions import prescriptions_bp
    from routes.customers import customers_bp
    from routes.suppliers import suppliers_bp
    from routes.reports import reports_bp

    app.register_blueprint(inventory_bp, url_prefix='/inventory')
    app.register_blueprint(sales_bp, url_prefix='/sales')
    app.register_blueprint(prescriptions_bp, url_prefix='/prescriptions')
    app.register_blueprint(customers_bp, url_prefix='/customers')
    app.register_blueprint(suppliers_bp, url_prefix='/suppliers')
    app.register_blueprint(reports_bp, url_prefix='/reports')

    # Jinja2 filters
    @app.template_filter('arabic_date')
    def arabic_date_filter(dt):
        if dt is None:
            return ''
        if isinstance(dt, (datetime, date)):
            months_ar = [
                '', 'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
                'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'
            ]
            if isinstance(dt, datetime):
                return f"{dt.day} {months_ar[dt.month]} {dt.year} {dt.strftime('%H:%M')}"
            return f"{dt.day} {months_ar[dt.month]} {dt.year}"
        return str(dt)

    @app.template_filter('currency')
    def currency_filter(value):
        if value is None:
            return '0.00 ر.س'
        return f'{float(value):,.2f} ر.س'

    @app.route('/')
    def index():
        today = date.today()
        today_start = datetime.combine(today, datetime.min.time())
        today_end = datetime.combine(today, datetime.max.time())

        # Stats
        total_medications = Medication.query.count()

        low_stock = Medication.query.filter(
            Medication.quantity <= Medication.min_quantity
        ).count()

        expiry_threshold = today + timedelta(days=30)
        expiring_soon = Medication.query.filter(
            Medication.expiry_date != None,
            Medication.expiry_date <= expiry_threshold,
            Medication.expiry_date >= today
        ).count()

        expired_count = Medication.query.filter(
            Medication.expiry_date != None,
            Medication.expiry_date < today
        ).count()

        today_sales_result = db.session.query(func.sum(Sale.final_amount)).filter(
            Sale.date >= today_start,
            Sale.date <= today_end
        ).scalar()
        today_sales = today_sales_result or 0.0

        today_sales_count = Sale.query.filter(
            Sale.date >= today_start,
            Sale.date <= today_end
        ).count()

        # Recent sales
        recent_sales = Sale.query.order_by(Sale.date.desc()).limit(10).all()

        # Low stock medications
        low_stock_meds = Medication.query.filter(
            Medication.quantity <= Medication.min_quantity
        ).order_by(Medication.quantity.asc()).limit(10).all()

        # Expiring medications
        expiry_threshold_90 = today + timedelta(days=90)
        expiring_meds = Medication.query.filter(
            Medication.expiry_date != None,
            Medication.expiry_date <= expiry_threshold_90
        ).order_by(Medication.expiry_date.asc()).limit(10).all()

        # Sales chart data - last 7 days
        sales_chart_labels = []
        sales_chart_data = []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            day_start = datetime.combine(day, datetime.min.time())
            day_end = datetime.combine(day, datetime.max.time())
            day_total = db.session.query(func.sum(Sale.final_amount)).filter(
                Sale.date >= day_start,
                Sale.date <= day_end
            ).scalar() or 0.0
            months_ar = ['', 'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
                         'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
            sales_chart_labels.append(f"{day.day}/{day.month}")
            sales_chart_data.append(round(day_total, 2))

        # Top selling medications
        top_meds_query = db.session.query(
            Medication.name,
            func.sum(SaleItem.quantity).label('total_qty')
        ).join(SaleItem, SaleItem.medication_id == Medication.id
        ).group_by(Medication.id
        ).order_by(func.sum(SaleItem.quantity).desc()
        ).limit(5).all()

        top_med_labels = [m.name for m in top_meds_query]
        top_med_data = [int(m.total_qty) for m in top_meds_query]

        return render_template('index.html',
            total_medications=total_medications,
            low_stock=low_stock,
            expiring_soon=expiring_soon,
            expired_count=expired_count,
            today_sales=today_sales,
            today_sales_count=today_sales_count,
            recent_sales=recent_sales,
            low_stock_meds=low_stock_meds,
            expiring_meds=expiring_meds,
            sales_chart_labels=sales_chart_labels,
            sales_chart_data=sales_chart_data,
            top_med_labels=top_med_labels,
            top_med_data=top_med_data,
        )

    with app.app_context():
        db.create_all()
        _seed_defaults()

    return app


def _seed_defaults():
    """Seed default categories if empty."""
    if Category.query.count() == 0:
        default_categories = [
            'مضادات حيوية', 'مسكنات الألم', 'أدوية القلب', 'أدوية السكري',
            'أدوية الضغط', 'فيتامينات ومكملات', 'أدوية الجهاز الهضمي',
            'أدوية الجهاز التنفسي', 'أدوية الجلدية', 'أدوية العيون والأذن',
            'مستلزمات طبية', 'منتجات التجميل والعناية'
        ]
        for cat_name in default_categories:
            db.session.add(Category(name=cat_name))
        db.session.commit()


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
