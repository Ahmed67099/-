const statusMap = {
  pending: { label: 'قيد الانتظار', cls: 'bg-yellow-100 text-yellow-800' },
  in_progress: { label: 'جاري العمل', cls: 'bg-blue-100 text-blue-800' },
  completed: { label: 'مكتمل', cls: 'bg-green-100 text-green-800' }
};

export default function StatusBadge({ status }) {
  const { label, cls } = statusMap[status] || { label: status, cls: 'bg-gray-100 text-gray-800' };
  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold ${cls}`}>
      {label}
    </span>
  );
}
