const { validationResult } = require('express-validator');
const customerModel = require('../models/customerModel');

const getAll = async (req, res, next) => {
  try {
    const { search } = req.query;
    const customers = await customerModel.findAll(req.userId, search);
    res.json({ customers });
  } catch (error) {
    next(error);
  }
};

const create = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
    const customer = await customerModel.create(req.userId, req.body);
    res.status(201).json({ customer });
  } catch (error) {
    next(error);
  }
};

const update = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
    const customer = await customerModel.update(req.params.id, req.userId, req.body);
    if (!customer) return res.status(404).json({ message: 'العميل غير موجود' });
    res.json({ customer });
  } catch (error) {
    next(error);
  }
};

const remove = async (req, res, next) => {
  try {
    const deleted = await customerModel.remove(req.params.id, req.userId);
    if (!deleted) return res.status(404).json({ message: 'العميل غير موجود' });
    res.json({ message: 'تم حذف العميل بنجاح' });
  } catch (error) {
    next(error);
  }
};

module.exports = { getAll, create, update, remove };
