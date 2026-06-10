from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Customer, Sale
from sqlalchemy import func

customers_bp = Blueprint('customers', __name__)


@customers_bp.route('/')
def list_customers():
    search = request.args.get('search', '')
    customer_type = request.args.get('customer_type', '')
    page = request.args.get('page', 1, type=int)

    query = Customer.query

    if search:
        query = query.filter(
            (Customer.name.ilike(f'%{search}%')) |
            (Customer.phone.ilike(f'%{search}%'))
        )
    if customer_type:
        query = query.filter(Customer.customer_type == customer_type)

    customers = query.order_by(Customer.name).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('customers/list.html',
        customers=customers,
        search=search,
        customer_type=customer_type,
    )


@customers_bp.route('/add', methods=['GET', 'POST'])
def add_customer():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('اسم العميل مطلوب', 'danger')
            return render_template('customers/add.html')

        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        customer_type = request.form.get('customer_type', 'regular')
        notes = request.form.get('notes', '').strip()

        customer = Customer(
            name=name,
            phone=phone,
            address=address,
            customer_type=customer_type,
            notes=notes,
        )
        db.session.add(customer)
        db.session.commit()
        flash(f'تم إضافة العميل "{name}" بنجاح', 'success')
        return redirect(url_for('customers.list_customers'))

    return render_template('customers/add.html')


@customers_bp.route('/edit/<int:cust_id>', methods=['GET', 'POST'])
def edit_customer(cust_id):
    customer = Customer.query.get_or_404(cust_id)

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('اسم العميل مطلوب', 'danger')
            return render_template('customers/edit.html', customer=customer)

        customer.name = name
        customer.phone = request.form.get('phone', '').strip()
        customer.address = request.form.get('address', '').strip()
        customer.customer_type = request.form.get('customer_type', 'regular')
        customer.notes = request.form.get('notes', '').strip()

        db.session.commit()
        flash(f'تم تحديث بيانات العميل "{name}" بنجاح', 'success')
        return redirect(url_for('customers.list_customers'))

    return render_template('customers/edit.html', customer=customer)


@customers_bp.route('/view/<int:cust_id>')
def view_customer(cust_id):
    customer = Customer.query.get_or_404(cust_id)
    sales = Sale.query.filter_by(customer_id=cust_id).order_by(Sale.date.desc()).limit(20).all()
    total_spent = db.session.query(func.sum(Sale.final_amount)).filter_by(customer_id=cust_id).scalar() or 0.0
    return render_template('customers/view.html',
        customer=customer,
        sales=sales,
        total_spent=total_spent,
    )


@customers_bp.route('/delete/<int:cust_id>', methods=['POST'])
def delete_customer(cust_id):
    customer = Customer.query.get_or_404(cust_id)
    name = customer.name
    db.session.delete(customer)
    db.session.commit()
    flash(f'تم حذف العميل "{name}"', 'warning')
    return redirect(url_for('customers.list_customers'))
