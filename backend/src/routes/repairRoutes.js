const express = require('express');
const router = express.Router();
const { body } = require('express-validator');
const repairController = require('../controllers/repairController');
const authMiddleware = require('../middleware/auth');

router.use(authMiddleware);

router.get('/', repairController.getAll);
router.post('/', [
  body('description').trim().notEmpty().withMessage('وصف المشكلة مطلوب')
], repairController.create);
router.put('/:id', [
  body('description').trim().notEmpty().withMessage('وصف المشكلة مطلوب')
], repairController.update);
router.delete('/:id', repairController.remove);

module.exports = router;
