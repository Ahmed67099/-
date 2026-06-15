const pool = require('../config/db');

const findAll = async (userId, status = '') => {
  let query = `
    SELECT r.*, c.name AS customer_name, c.phone AS customer_phone
    FROM repair_orders r
    LEFT JOIN customers c ON r.customer_id = c.id
    WHERE r.user_id = $1
  `;
  const params = [userId];
  if (status) {
    query += ' AND r.status = $2';
    params.push(status);
  }
  query += ' ORDER BY r.created_at DESC';
  const { rows } = await pool.query(query, params);
  return rows;
};

const findById = async (id, userId) => {
  const { rows } = await pool.query(
    `SELECT r.*, c.name AS customer_name
     FROM repair_orders r
     LEFT JOIN customers c ON r.customer_id = c.id
     WHERE r.id = $1 AND r.user_id = $2`,
    [id, userId]
  );
  return rows[0];
};

const create = async (userId, { customerId, carMake, carModel, carYear, carPlate, description, cost, status }) => {
  const { rows } = await pool.query(
    `INSERT INTO repair_orders
     (user_id, customer_id, car_make, car_model, car_year, car_plate, description, cost, status)
     VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9) RETURNING *`,
    [userId, customerId || null, carMake || null, carModel || null, carYear || null,
     carPlate || null, description, cost || 0, status || 'pending']
  );
  return rows[0];
};

const update = async (id, userId, { customerId, carMake, carModel, carYear, carPlate, description, cost, status }) => {
  const { rows } = await pool.query(
    `UPDATE repair_orders SET
     customer_id = $1, car_make = $2, car_model = $3, car_year = $4,
     car_plate = $5, description = $6, cost = $7, status = $8, updated_at = NOW()
     WHERE id = $9 AND user_id = $10 RETURNING *`,
    [customerId || null, carMake || null, carModel || null, carYear || null,
     carPlate || null, description, cost || 0, status, id, userId]
  );
  return rows[0];
};

const remove = async (id, userId) => {
  const { rows } = await pool.query(
    'DELETE FROM repair_orders WHERE id = $1 AND user_id = $2 RETURNING id',
    [id, userId]
  );
  return rows[0];
};

const getStats = async (userId) => {
  const { rows } = await pool.query(
    `SELECT
       COUNT(*) AS total,
       COUNT(*) FILTER (WHERE status = 'pending') AS pending,
       COUNT(*) FILTER (WHERE status = 'in_progress') AS in_progress,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed,
       COALESCE(SUM(cost) FILTER (WHERE status = 'completed'), 0) AS total_revenue
     FROM repair_orders WHERE user_id = $1`,
    [userId]
  );
  return rows[0];
};

const getMonthlyStats = async (userId) => {
  const { rows } = await pool.query(
    `SELECT
       TO_CHAR(created_at, 'Mon YYYY') AS month,
       COUNT(*) AS orders,
       COALESCE(SUM(cost), 0) AS revenue
     FROM repair_orders
     WHERE user_id = $1 AND created_at >= NOW() - INTERVAL '6 months'
     GROUP BY TO_CHAR(created_at, 'Mon YYYY'), DATE_TRUNC('month', created_at)
     ORDER BY DATE_TRUNC('month', created_at)`,
    [userId]
  );
  return rows;
};

const getRecentActivity = async (userId) => {
  const { rows } = await pool.query(
    `SELECT r.id, r.description, r.status, r.cost, r.created_at,
            c.name AS customer_name, r.car_make, r.car_model
     FROM repair_orders r
     LEFT JOIN customers c ON r.customer_id = c.id
     WHERE r.user_id = $1
     ORDER BY r.created_at DESC LIMIT 5`,
    [userId]
  );
  return rows;
};

module.exports = { findAll, findById, create, update, remove, getStats, getMonthlyStats, getRecentActivity };
