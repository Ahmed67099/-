const { validationResult } = require('express-validator');
const repairModel = require('../models/repairModel');

const getAll = async (req, res, next) => {
  try {
    const { status } = req.query;
    const repairs = await repairModel.findAll(req.userId, status);
    res.json({ repairs });
  } catch (error) {
    next(error);
  }
};

const create = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
    const repair = await repairModel.create(req.userId, req.body);
    res.status(201).json({ repair });
  } catch (error) {
    next(error);
  }
};

const update = async (req, res, next) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
    const repair = await repairModel.update(req.params.id, req.userId, req.body);
    if (!repair) return res.status(404).json({ message: 'طلب الإصلاح غير موجود' });
    res.json({ repair });
  } catch (error) {
    next(error);
  }
};

const remove = async (req, res, next) => {
  try {
    const deleted = await repairModel.remove(req.params.id, req.userId);
    if (!deleted) return res.status(404).json({ message: 'طلب الإصلاح غير موجود' });
    res.json({ message: 'تم حذف طلب الإصلاح بنجاح' });
  } catch (error) {
    next(error);
  }
};

module.exports = { getAll, create, update, remove };
