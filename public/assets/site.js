// Shared helpers
window.VND = n => (Math.round(n) || 0).toLocaleString('vi-VN') + ' đ';
window.num = v => {
  if (typeof v === 'number') return v;
  return parseFloat(String(v).replace(/[^\d.,-]/g, '').replace(/\./g, '').replace(',', '.')) || 0;
};
// Format money inputs with thousands separators while typing
document.addEventListener('DOMContentLoaded', () => document.querySelectorAll('input[data-money]').forEach(el => {
  const fmt = () => {
    const n = num(el.value);
    el.value = n ? n.toLocaleString('vi-VN') : '';
  };
  el.addEventListener('input', fmt);
  fmt();
}));
