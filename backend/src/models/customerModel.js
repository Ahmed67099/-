const pool = require('../config/db');

const findAll = async (userId, search = '') => {
  let query = 'SELECT * FROM customers WHERE user_id = $1';
  const params = [userId];
  if (search) {
    query += ' AND (name ILIKE $2 OR phone ILIKE $2 OR email ILIKE $2)';
    params.push(`%${search}%`);
  }
  query += ' ORDER BY created_at DESC';
  const { rows } = await pool.query(query, params);
  return rows;
};

const findById = async (id, userId) => {
  const { rows } = await pool.query(
    'SELECT * FROM customers WHERE id = $1 AND user_id = $2',
    [id, userId]
  );
  return rows[0];
};

const create = async (userId, { name, phone, email }) => {
  const { rows } = await pool.query(
    'INSERT INTO customers (user_id, name, phone, email) VALUES ($1, $2, $3, $4) RETURNING *',
    [userId, name, phone || null, email || null]
  );
  return rows[0];
};

const update = async (id, userId, { name, phone, email }) => {
  const { rows } = await pool.query(
    'UPDATE customers SET name = $1, phone = $2, email = $3 WHERE id = $4 AND user_id = $5 RETURNING *',
    [name, phone || null, email || null, id, userId]
  );
  return rows[0];
};

const remove = async (id, userId) => {
  const { rows } = await pool.query(
    'DELETE FROM customers WHERE id = $1 AND user_id = $2 RETURNING id',
    [id, userId]
  );
  return rows[0];
};

const count = async (userId) => {
  const { rows } = await pool.query(
    'SELECT COUNT(*) FROM customers WHERE user_id = $1',
    [userId]
  );
  return parseInt(rows[0].count);
};

module.exports = { findAll, findById, create, update, remove, count };
