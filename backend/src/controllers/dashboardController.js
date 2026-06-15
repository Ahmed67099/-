const repairModel = require('../models/repairModel');
const customerModel = require('../models/customerModel');

const getStats = async (req, res, next) => {
  try {
    const [repairStats, customerCount, monthlyStats, recentActivity] = await Promise.all([
      repairModel.getStats(req.userId),
      customerModel.count(req.userId),
      repairModel.getMonthlyStats(req.userId),
      repairModel.getRecentActivity(req.userId)
    ]);

    res.json({
      stats: {
        totalCustomers: customerCount,
        totalRepairs: parseInt(repairStats.total),
        pendingRepairs: parseInt(repairStats.pending),
        inProgressRepairs: parseInt(repairStats.in_progress),
        completedRepairs: parseInt(repairStats.completed),
        totalRevenue: parseFloat(repairStats.total_revenue)
      },
      monthlyStats,
      recentActivity
    });
  } catch (error) {
    next(error);
  }
};

module.exports = { getStats };
