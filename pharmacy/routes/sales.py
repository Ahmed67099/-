from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, Sale, SaleItem, Medication, Customer
from datetime import datetime, date

sales_bp = Blueprint('sales', __name__)


@sales_bp.route('/')
def history():
    page = request.args.get('page', 1, type=int)
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    payment_method = request.args.get('payment_method', '')

    query = Sale.query

    if date_from:
        try:
            df = datetime.strptime(date_from, '%Y-%m-%d')
            query = query.filter(Sale.date >= df)
        except ValueError:
            pass

    if date_to:
        try:
            dt = datetime.strptime(date_to, '%Y-%m-%d')
            from datetime import timedelta
            dt = dt + timedelta(days=1)
            query = query.filter(Sale.date < dt)
        except ValueError:
            pass

    if payment_method:
        query = query.filter(Sale.payment_method == payment_method)

    sales = query.order_by(Sale.date.desc()).paginate(page=page, per_page=20, error_out=False)

    return render_template('sales/history.html',
        sales=sales,
        date_from=date_from,
        date_to=date_to,
        payment_method=payment_method,
    )


@sales_bp.route('/pos')
def pos():
    customers = Customer.query.order_by(Customer.name).all()
    return render_template('sales/pos.html', customers=customers)


@sales_bp.route('/create', methods=['POST'])
def create_sale():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'بيانات غير صحيحة'}), 400

    items = data.get('items', [])
    if not items:
        return jsonify({'success': False, 'message': 'لا توجد أصناف في الفاتورة'}), 400

    customer_id = data.get('customer_id') or None
    payment_method = data.get('payment_method', 'cash')
    discount = float(data.get('discount', 0))
    notes = data.get('notes', '')

    total_amount = 0.0
    sale_items = []

    for item in items:
        med_id = item.get('medication_id')
        qty = int(item.get('quantity', 0))
        if qty <= 0:
            continue
        med = Medication.query.get(med_id)
        if not med:
            return jsonify({'success': False, 'message': f'الدواء غير موجود: {med_id}'}), 400
        if med.quantity < qty:
            return jsonify({'success': False, 'message': f'الكمية غير كافية للدواء: {med.name} (المتوفر: {med.quantity})'}), 400

        unit_price = med.price_sell
        total_price = unit_price * qty
        total_amount += total_price
        sale_items.append((med, qty, unit_price, total_price))

    discount_amount = min(discount, total_amount)
    final_amount = total_amount - discount_amount

    sale = Sale(
        customer_id=int(customer_id) if customer_id else None,
        total_amount=round(total_amount, 2),
        discount=round(discount_amount, 2),
        final_amount=round(final_amount, 2),
        payment_method=payment_method,
        notes=notes,
    )
    db.session.add(sale)
    db.session.flush()

    for med, qty, unit_price, total_price in sale_items:
        si = SaleItem(
            sale_id=sale.id,
            medication_id=med.id,
            quantity=qty,
            unit_price=unit_price,
            total_price=total_price,
        )
        db.session.add(si)
        med.quantity -= qty

    db.session.commit()

    return jsonify({
        'success': True,
        'sale_id': sale.id,
        'message': f'تم تسجيل الفاتورة رقم #{sale.id} بنجاح',
    })


@sales_bp.route('/receipt/<int:sale_id>')
def receipt(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    return render_template('sales/receipt.html', sale=sale)


@sales_bp.route('/delete/<int:sale_id>', methods=['POST'])
def delete_sale(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    # Restore quantities
    for item in sale.items:
        med = Medication.query.get(item.medication_id)
        if med:
            med.quantity += item.quantity
    db.session.delete(sale)
    db.session.commit()
    flash(f'تم حذف الفاتورة رقم #{sale_id} واسترجاع الكميات', 'warning')
    return redirect(url_for('sales.history'))
