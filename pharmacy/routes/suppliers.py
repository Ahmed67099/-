from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Supplier, Medication, Purchase, PurchaseItem
from sqlalchemy import func

suppliers_bp = Blueprint('suppliers', __name__)


@suppliers_bp.route('/')
def list_suppliers():
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    query = Supplier.query
    if search:
        query = query.filter(
            (Supplier.name.ilike(f'%{search}%')) |
            (Supplier.contact_person.ilike(f'%{search}%')) |
            (Supplier.phone.ilike(f'%{search}%'))
        )

    suppliers = query.order_by(Supplier.name).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('suppliers/list.html',
        suppliers=suppliers,
        search=search,
    )


@suppliers_bp.route('/add', methods=['GET', 'POST'])
def add_supplier():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('اسم المورد مطلوب', 'danger')
            return render_template('suppliers/add.html')

        supplier = Supplier(
            name=name,
            phone=request.form.get('phone', '').strip(),
            email=request.form.get('email', '').strip(),
            address=request.form.get('address', '').strip(),
            contact_person=request.form.get('contact_person', '').strip(),
        )
        db.session.add(supplier)
        db.session.commit()
        flash(f'تم إضافة المورد "{name}" بنجاح', 'success')
        return redirect(url_for('suppliers.list_suppliers'))

    return render_template('suppliers/add.html')


@suppliers_bp.route('/edit/<int:sup_id>', methods=['GET', 'POST'])
def edit_supplier(sup_id):
    supplier = Supplier.query.get_or_404(sup_id)

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('اسم المورد مطلوب', 'danger')
            return render_template('suppliers/edit.html', supplier=supplier)

        supplier.name = name
        supplier.phone = request.form.get('phone', '').strip()
        supplier.email = request.form.get('email', '').strip()
        supplier.address = request.form.get('address', '').strip()
        supplier.contact_person = request.form.get('contact_person', '').strip()

        db.session.commit()
        flash(f'تم تحديث بيانات المورد "{name}" بنجاح', 'success')
        return redirect(url_for('suppliers.list_suppliers'))

    return render_template('suppliers/edit.html', supplier=supplier)


@suppliers_bp.route('/view/<int:sup_id>')
def view_supplier(sup_id):
    supplier = Supplier.query.get_or_404(sup_id)
    medications = Medication.query.filter_by(supplier_id=sup_id).order_by(Medication.name).all()
    return render_template('suppliers/view.html',
        supplier=supplier,
        medications=medications,
    )


@suppliers_bp.route('/delete/<int:sup_id>', methods=['POST'])
def delete_supplier(sup_id):
    supplier = Supplier.query.get_or_404(sup_id)
    if supplier.medications:
        flash('لا يمكن حذف مورد مرتبط بأدوية. قم بتغيير مورد الأدوية أولاً.', 'danger')
        return redirect(url_for('suppliers.list_suppliers'))
    name = supplier.name
    db.session.delete(supplier)
    db.session.commit()
    flash(f'تم حذف المورد "{name}"', 'warning')
    return redirect(url_for('suppliers.list_suppliers'))
