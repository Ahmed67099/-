import { useLocation } from 'react-router-dom';

const titles = {
  '/dashboard': 'لوحة التحكم',
  '/customers': 'العملاء',
  '/repairs': 'طلبات الإصلاح',
  '/settings': 'الإعدادات'
};

export default function Header() {
  const { pathname } = useLocation();
  const title = titles[pathname] || 'نظام ورشتي';

  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4">
      <h2 className="text-xl font-bold text-gray-800">{title}</h2>
    </header>
  );
}
