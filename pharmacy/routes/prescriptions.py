from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Prescription, PrescriptionItem, Medication, Customer
from datetime import datetime

prescriptions_bp = Blueprint('prescriptions', __name__)


@prescriptions_bp.route('/')
def list_prescriptions():
    status_filter = request.args.get('status', '')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    query = Prescription.query

    if status_filter:
        query = query.filter(Prescription.status == status_filter)
    if search:
        query = query.join(Customer, isouter=True).filter(
            (Customer.name.ilike(f'%{search}%')) |
            (Prescription.doctor_name.ilike(f'%{search}%'))
        )

    prescriptions = query.order_by(Prescription.date.desc()).paginate(
        page=page, per_page=20, error_out=False
    )

    return render_template('prescriptions/list.html',
        prescriptions=prescriptions,
        status_filter=status_filter,
        search=search,
    )


@prescriptions_bp.route('/add', methods=['GET', 'POST'])
def add_prescription():
    customers = Customer.query.order_by(Customer.name).all()
    medications = Medication.query.order_by(Medication.name).all()

    if request.method == 'POST':
        customer_id = request.form.get('customer_id') or None
        doctor_name = request.form.get('doctor_name', '').strip()
        notes = request.form.get('notes', '').strip()
        status = request.form.get('status', 'pending')

        prescription = Prescription(
            customer_id=int(customer_id) if customer_id else None,
            doctor_name=doctor_name,
            notes=notes,
            status=status,
        )
        db.session.add(prescription)
        db.session.flush()

        med_ids = request.form.getlist('medication_id[]')
        quantities = request.form.getlist('quantity[]')
        instructions_list = request.form.getlist('instructions[]')

        for i, med_id in enumerate(med_ids):
            if not med_id:
                continue
            try:
                qty = int(quantities[i]) if i < len(quantities) else 1
            except (ValueError, IndexError):
                qty = 1
            instr = instructions_list[i] if i < len(instructions_list) else ''

            item = PrescriptionItem(
                prescription_id=prescription.id,
                medication_id=int(med_id),
                quantity=qty,
                instructions=instr,
            )
            db.session.add(item)

        db.session.commit()
        flash(f'تم إضافة الوصفة الطبية رقم #{prescription.id} بنجاح', 'success')
        return redirect(url_for('prescriptions.list_prescriptions'))

    return render_template('prescriptions/add.html',
        customers=customers,
        medications=medications,
    )


@prescriptions_bp.route('/view/<int:pres_id>')
def view_prescription(pres_id):
    prescription = Prescription.query.get_or_404(pres_id)
    return render_template('prescriptions/view.html', prescription=prescription)


@prescriptions_bp.route('/status/<int:pres_id>', methods=['POST'])
def update_status(pres_id):
    prescription = Prescription.query.get_or_404(pres_id)
    new_status = request.form.get('status')
    if new_status in ('pending', 'dispensed'):
        prescription.status = new_status
        db.session.commit()
        status_label = 'تم الصرف' if new_status == 'dispensed' else 'قيد الانتظار'
        flash(f'تم تحديث حالة الوصفة إلى: {status_label}', 'success')
    return redirect(url_for('prescriptions.list_prescriptions'))


@prescriptions_bp.route('/delete/<int:pres_id>', methods=['POST'])
def delete_prescription(pres_id):
    prescription = Prescription.query.get_or_404(pres_id)
    db.session.delete(prescription)
    db.session.commit()
    flash(f'تم حذف الوصفة الطبية رقم #{pres_id}', 'warning')
    return redirect(url_for('prescriptions.list_prescriptions'))
