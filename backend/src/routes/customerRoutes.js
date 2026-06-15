const express = require('express');
const router = express.Router();
const { body } = require('express-validator');
const customerController = require('../controllers/customerController');
const authMiddleware = require('../middleware/auth');

router.use(authMiddleware);

router.get('/', customerController.getAll);
router.post('/', [
  body('name').trim().notEmpty().withMessage('اسم العميل مطلوب')
], customerController.create);
router.put('/:id', [
  body('name').trim().notEmpty().withMessage('اسم العميل مطلوب')
], customerController.update);
router.delete('/:id', customerController.remove);

module.exports = router;
