require('dotenv').config();
const bcrypt = require('bcryptjs');
const pool = require('../src/config/db');

async function seed() {
  console.log('🌱 بدء إضافة البيانات التجريبية...');

  await pool.query('TRUNCATE repair_orders, customers, users RESTART IDENTITY CASCADE');

  const hash1 = await bcrypt.hash('password123', 12);
  const hash2 = await bcrypt.hash('password123', 12);

  const { rows: users } = await pool.query(
    `INSERT INTO users (name, email, password_hash, role) VALUES
     ('أحمد محمد', 'ahmed@warshati.com', $1, 'workshop_owner'),
     ('سارة علي', 'sara@warshati.com', $2, 'workshop_owner')
     RETURNING id`,
    [hash1, hash2]
  );

  const user1 = users[0].id;
  const user2 = users[1].id;

  const { rows: customers1 } = await pool.query(
    `INSERT INTO customers (user_id, name, phone, email) VALUES
     ($1, 'خالد العتيبي', '0501234567', 'khaled@email.com'),
     ($1, 'فيصل الزهراني', '0551234567', 'faisal@email.com'),
     ($1, 'محمد الغامدي', '0561234567', 'mohammed@email.com')
     RETURNING id`,
    [user1]
  );

  await pool.query(
    `INSERT INTO customers (user_id, name, phone, email) VALUES
     ($1, 'نورة السبيعي', '0571234567', 'noura@email.com'),
     ($1, 'عبدالله الحربي', '0581234567', 'abdullah@email.com')`,
    [user2]
  );

  await pool.query(
    `INSERT INTO repair_orders (user_id, customer_id, car_make, car_model, car_year, car_plate, description, cost, status, created_at) VALUES
     ($1, $2, 'تويوتا', 'كامري', 2020, 'ABC 1234', 'تغيير زيت وفلتر', 250, 'completed', NOW() - INTERVAL '5 days'),
     ($1, $3, 'هوندا', 'سيفيك', 2019, 'XYZ 5678', 'إصلاح الفرامل الأمامية', 800, 'in_progress', NOW() - INTERVAL '2 days'),
     ($1, $4, 'نيسان', 'التيما', 2021, 'DEF 9012', 'فحص شامل وتشخيص', 150, 'pending', NOW() - INTERVAL '1 day'),
     ($1, $2, 'تويوتا', 'كامري', 2020, 'ABC 1234', 'استبدال البطارية', 400, 'completed', NOW() - INTERVAL '10 days'),
     ($1, $3, 'هوندا', 'سيفيك', 2019, 'XYZ 5678', 'إصلاح مكيف الهواء', 1200, 'pending', NOW())`,
    [user1, customers1[0].id, customers1[1].id, customers1[2].id]
  );

  console.log('✅ تم إضافة البيانات التجريبية بنجاح');
  console.log('📧 المستخدم الأول: ahmed@warshati.com / password123');
  console.log('📧 المستخدم الثاني: sara@warshati.com / password123');
  process.exit(0);
}

seed().catch(err => {
  console.error('❌ خطأ:', err);
  process.exit(1);
});
