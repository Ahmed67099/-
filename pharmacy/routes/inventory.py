from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Medication, Category, Supplier
from datetime import date, timedelta

inventory_bp = Blueprint('inventory', __name__)


@inventory_bp.route('/')
def list_medications():
    search = request.args.get('search', '')
    category_id = request.args.get('category_id', '')
    supplier_id = request.args.get('supplier_id', '')
    stock_filter = request.args.get('stock_filter', '')
    expiry_filter = request.args.get('expiry_filter', '')

    query = Medication.query

    if search:
        query = query.filter(
            (Medication.name.ilike(f'%{search}%')) |
            (Medication.scientific_name.ilike(f'%{search}%')) |
            (Medication.barcode.ilike(f'%{search}%'))
        )
    if category_id:
        query = query.filter(Medication.category_id == int(category_id))
    if supplier_id:
        query = query.filter(Medication.supplier_id == int(supplier_id))

    today = date.today()
    if stock_filter == 'low':
        query = query.filter(Medication.quantity <= Medication.min_quantity, Medication.quantity > 0)
    elif stock_filter == 'out':
        query = query.filter(Medication.quantity <= 0)

    if expiry_filter == 'expired':
        query = query.filter(Medication.expiry_date < today)
    elif expiry_filter == 'soon':
        threshold = today + timedelta(days=30)
        query = query.filter(Medication.expiry_date >= today, Medication.expiry_date <= threshold)

    medications = query.order_by(Medication.name).all()
    categories = Category.query.order_by(Category.name).all()
    suppliers = Supplier.query.order_by(Supplier.name).all()

    return render_template('inventory/list.html',
        medications=medications,
        categories=categories,
        suppliers=suppliers,
        search=search,
        category_id=category_id,
        supplier_id=supplier_id,
        stock_filter=stock_filter,
        expiry_filter=expiry_filter,
    )


@inventory_bp.route('/add', methods=['GET', 'POST'])
def add_medication():
    categories = Category.query.order_by(Category.name).all()
    suppliers = Supplier.query.order_by(Supplier.name).all()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('اسم الدواء مطلوب', 'danger')
            return render_template('inventory/add.html', categories=categories, suppliers=suppliers)

        price_sell_raw = request.form.get('price_sell', '0')
        try:
            price_sell = float(price_sell_raw)
        except ValueError:
            flash('سعر البيع يجب أن يكون رقماً', 'danger')
            return render_template('inventory/add.html', categories=categories, suppliers=suppliers)

        barcode = request.form.get('barcode', '').strip() or None
        if barcode and Medication.query.filter_by(barcode=barcode).first():
            flash('الباركود مستخدم بالفعل', 'danger')
            return render_template('inventory/add.html', categories=categories, suppliers=suppliers)

        expiry_raw = request.form.get('expiry_date', '').strip()
        expiry_date = None
        if expiry_raw:
            try:
                from datetime import datetime
                expiry_date = datetime.strptime(expiry_raw, '%Y-%m-%d').date()
            except ValueError:
                flash('تاريخ الانتهاء غير صحيح', 'danger')
                return render_template('inventory/add.html', categories=categories, suppliers=suppliers)

        cat_id = request.form.get('category_id') or None
        sup_id = request.form.get('supplier_id') or None

        med = Medication(
            name=name,
            scientific_name=request.form.get('scientific_name', '').strip(),
            category_id=int(cat_id) if cat_id else None,
            unit=request.form.get('unit', '').strip(),
            price_buy=float(request.form.get('price_buy', 0) or 0),
            price_sell=price_sell,
            quantity=int(request.form.get('quantity', 0) or 0),
            min_quantity=int(request.form.get('min_quantity', 10) or 10),
            expiry_date=expiry_date,
            supplier_id=int(sup_id) if sup_id else None,
            barcode=barcode,
            description=request.form.get('description', '').strip(),
        )
        db.session.add(med)
        db.session.commit()
        flash(f'تم إضافة الدواء "{name}" بنجاح', 'success')
        return redirect(url_for('inventory.list_medications'))

    return render_template('inventory/add.html', categories=categories, suppliers=suppliers)


@inventory_bp.route('/edit/<int:med_id>', methods=['GET', 'POST'])
def edit_medication(med_id):
    med = Medication.query.get_or_404(med_id)
    categories = Category.query.order_by(Category.name).all()
    suppliers = Supplier.query.order_by(Supplier.name).all()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('اسم الدواء مطلوب', 'danger')
            return render_template('inventory/edit.html', med=med, categories=categories, suppliers=suppliers)

        barcode = request.form.get('barcode', '').strip() or None
        if barcode:
            existing = Medication.query.filter_by(barcode=barcode).first()
            if existing and existing.id != med_id:
                flash('الباركود مستخدم بالفعل لدواء آخر', 'danger')
                return render_template('inventory/edit.html', med=med, categories=categories, suppliers=suppliers)

        expiry_raw = request.form.get('expiry_date', '').strip()
        expiry_date = None
        if expiry_raw:
            try:
                from datetime import datetime
                expiry_date = datetime.strptime(expiry_raw, '%Y-%m-%d').date()
            except ValueError:
                flash('تاريخ الانتهاء غير صحيح', 'danger')
                return render_template('inventory/edit.html', med=med, categories=categories, suppliers=suppliers)

        cat_id = request.form.get('category_id') or None
        sup_id = request.form.get('supplier_id') or None

        med.name = name
        med.scientific_name = request.form.get('scientific_name', '').strip()
        med.category_id = int(cat_id) if cat_id else None
        med.unit = request.form.get('unit', '').strip()
        med.price_buy = float(request.form.get('price_buy', 0) or 0)
        med.price_sell = float(request.form.get('price_sell', 0) or 0)
        med.quantity = int(request.form.get('quantity', 0) or 0)
        med.min_quantity = int(request.form.get('min_quantity', 10) or 10)
        med.expiry_date = expiry_date
        med.supplier_id = int(sup_id) if sup_id else None
        med.barcode = barcode
        med.description = request.form.get('description', '').strip()

        db.session.commit()
        flash(f'تم تحديث بيانات "{name}" بنجاح', 'success')
        return redirect(url_for('inventory.list_medications'))

    return render_template('inventory/edit.html', med=med, categories=categories, suppliers=suppliers)


@inventory_bp.route('/delete/<int:med_id>', methods=['POST'])
def delete_medication(med_id):
    med = Medication.query.get_or_404(med_id)
    name = med.name
    db.session.delete(med)
    db.session.commit()
    flash(f'تم حذف الدواء "{name}"', 'warning')
    return redirect(url_for('inventory.list_medications'))


@inventory_bp.route('/search-ajax')
def search_ajax():
    """AJAX endpoint to search medications for POS."""
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([])
    meds = Medication.query.filter(
        (Medication.name.ilike(f'%{q}%')) |
        (Medication.barcode == q)
    ).filter(Medication.quantity > 0).limit(10).all()
    results = []
    for m in meds:
        results.append({
            'id': m.id,
            'name': m.name,
            'scientific_name': m.scientific_name or '',
            'price_sell': m.price_sell,
            'quantity': m.quantity,
            'barcode': m.barcode or '',
            'unit': m.unit or '',
        })
    return jsonify(results)


@inventory_bp.route('/categories')
def categories():
    cats = Category.query.order_by(Category.name).all()
    return render_template('inventory/categories.html', categories=cats)


@inventory_bp.route('/categories/add', methods=['POST'])
def add_category():
    name = request.form.get('name', '').strip()
    if not name:
        flash('اسم التصنيف مطلوب', 'danger')
        return redirect(url_for('inventory.categories'))
    if Category.query.filter_by(name=name).first():
        flash('هذا التصنيف موجود بالفعل', 'warning')
        return redirect(url_for('inventory.categories'))
    db.session.add(Category(name=name))
    db.session.commit()
    flash(f'تم إضافة التصنيف "{name}"', 'success')
    return redirect(url_for('inventory.categories'))


@inventory_bp.route('/categories/delete/<int:cat_id>', methods=['POST'])
def delete_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    if cat.medications:
        flash('لا يمكن حذف تصنيف يحتوي على أدوية', 'danger')
        return redirect(url_for('inventory.categories'))
    db.session.delete(cat)
    db.session.commit()
    flash('تم حذف التصنيف', 'warning')
    return redirect(url_for('inventory.categories'))
