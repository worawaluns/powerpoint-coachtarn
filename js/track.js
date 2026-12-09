/* นับเส้นทางลูกค้า: เข้าเว็บ -> กดสั่งซื้อ -> เปิดหน้าโอน -> สลับไปแท็บเลขบัญชี -> โอนจริง
 *
 * visitor_id สุ่มครั้งเดียวต่อเครื่อง เก็บใน localStorage คีย์ ct_vid
 * ออเดอร์เก็บ id ตัวเดียวกัน (คอลัมน์ orders.visitor_id) จะได้จับคู่ได้ว่าใครโอนจริง
 *
 * เงียบที่สุด: ยิงแบบ fire-and-forget พลาดก็ปล่อย ห้ามมีอะไรไปขวางหน้าเว็บ
 * ไม่แตะหน้าตาหรือข้อความบนหน้าใดๆ
 */
(function () {
  var API  = 'https://uyubtzyhuqalmjpjhmap.supabase.co';
  var ANON = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InV5dWJ0enlodXFhbG1qcGpobWFwIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzM3MjkzNjQsImV4cCI6MjA4OTMwNTM2NH0.z11wUqyRWOSsI5o_STNZWZx-e1HV7UuLe7bEtipk3nQ';

  function vid() {
    var v = null;
    try { v = localStorage.getItem('ct_vid'); } catch (e) {}
    if (!v) {
      v = 'v' + Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
      try { localStorage.setItem('ct_vid', v); } catch (e) {}
    }
    return v;
  }

  function send(name) {
    try {
      fetch(API + '/rest/v1/events', {
        method   : 'POST',
        keepalive: true,
        headers  : { 'Authorization': 'Bearer ' + ANON, 'apikey': ANON,
                     'Content-Type': 'application/json', 'Prefer': 'return=minimal' },
        body     : JSON.stringify({ visitor_id: vid(), name: name, host: location.hostname }),
      }).catch(function () {});
    } catch (e) {}
  }

  window.ctVid   = vid;
  window.ctTrack = send;

  // เข้าเว็บ: ครั้งเดียวต่อแท็บ กด refresh ไม่นับซ้ำ
  try {
    if (!sessionStorage.getItem('ct_ev_site')) { sessionStorage.setItem('ct_ev_site', '1'); send('site_view'); }
  } catch (e) { send('site_view'); }

  // กดปุ่มสั่งซื้อ = เริ่ม checkout (ทุกปุ่มบนเว็บลิงก์ไป order.html หรือ /order)
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    if (/(^|\/)order(\.html)?([?#]|$)/.test(a.getAttribute('href') || '')) send('checkout');
  }, true);
})();
