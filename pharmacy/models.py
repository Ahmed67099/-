from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()


class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    medications = db.relationship('Medication', backref='category_rel', lazy=True)

    def __repr__(self):
        return f'<Category {self.name}>'


class Supplier(db.Model):
    __tablename__ = 'suppliers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.Text)
    contact_person = db.Column(db.String(150))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    medications = db.relationship('Medication', backref='supplier_rel', lazy=True)
    purchases = db.relationship('Purchase', backref='supplier_rel', lazy=True)

    def __repr__(self):
        return f'<Supplier {self.name}>'


class Medication(db.Model):
    __tablename__ = 'medications'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    scientific_name = db.Column(db.String(200))
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    unit = db.Column(db.String(50))
    price_buy = db.Column(db.Float, default=0.0)
    price_sell = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=0)
    min_quantity = db.Column(db.Integer, default=10)
    expiry_date = db.Column(db.Date)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'))
    barcode = db.Column(db.String(100), unique=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def stock_status(self):
        if self.quantity <= 0:
            return 'out'
        elif self.quantity <= self.min_quantity:
            return 'low'
        elif self.quantity <= self.min_quantity * 2:
            return 'warning'
        return 'ok'

    @property
    def expiry_status(self):
        if not self.expiry_date:
            return 'unknown'
        today = date.today()
        days_left = (self.expiry_date - today).days
        if days_left < 0:
            return 'expired'
        elif days_left <= 30:
            return 'expiring_soon'
        elif days_left <= 90:
            return 'expiring_warning'
        return 'ok'

    @property
    def days_until_expiry(self):
        if not self.expiry_date:
            return None
        return (self.expiry_date - date.today()).days

    def __repr__(self):
        return f'<Medication {self.name}>'


class Customer(db.Model):
    __tablename__ = 'customers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    customer_type = db.Column(db.String(20), default='regular')  # regular / insurance
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    sales = db.relationship('Sale', backref='customer_rel', lazy=True)
    prescriptions = db.relationship('Prescription', backref='customer_rel', lazy=True)

    def __repr__(self):
        return f'<Customer {self.name}>'


class Sale(db.Model):
    __tablename__ = 'sales'
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=True)
    total_amount = db.Column(db.Float, default=0.0)
    discount = db.Column(db.Float, default=0.0)
    final_amount = db.Column(db.Float, default=0.0)
    payment_method = db.Column(db.String(20), default='cash')  # cash / card / insurance
    notes = db.Column(db.Text)
    items = db.relationship('SaleItem', backref='sale_rel', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Sale {self.id} - {self.final_amount}>'


class SaleItem(db.Model):
    __tablename__ = 'sale_items'
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sales.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medications.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    medication = db.relationship('Medication', backref='sale_items')

    def __repr__(self):
        return f'<SaleItem {self.medication_id} x{self.quantity}>'


class Prescription(db.Model):
    __tablename__ = 'prescriptions'
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=True)
    doctor_name = db.Column(db.String(200))
    notes = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending / dispensed
    items = db.relationship('PrescriptionItem', backref='prescription_rel', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Prescription {self.id}>'


class PrescriptionItem(db.Model):
    __tablename__ = 'prescription_items'
    id = db.Column(db.Integer, primary_key=True)
    prescription_id = db.Column(db.Integer, db.ForeignKey('prescriptions.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medications.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    instructions = db.Column(db.Text)
    medication = db.relationship('Medication', backref='prescription_items')

    def __repr__(self):
        return f'<PrescriptionItem {self.medication_id}>'


class Purchase(db.Model):
    __tablename__ = 'purchases'
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=True)
    total_amount = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text)
    items = db.relationship('PurchaseItem', backref='purchase_rel', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Purchase {self.id}>'


class PurchaseItem(db.Model):
    __tablename__ = 'purchase_items'
    id = db.Column(db.Integer, primary_key=True)
    purchase_id = db.Column(db.Integer, db.ForeignKey('purchases.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medications.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    medication = db.relationship('Medication', backref='purchase_items')

    def __repr__(self):
        return f'<PurchaseItem {self.medication_id}>'
