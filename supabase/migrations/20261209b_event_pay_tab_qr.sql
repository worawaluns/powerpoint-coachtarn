-- หน้าโอนสลับค่าเริ่มเป็น "เลขบัญชี" แล้ว (ลูกค้าอายุมากคุ้นกับคัดลอกเลขมากกว่าสแกน)
-- event ที่น่าสนใจจึงกลับด้าน: ไม่ใช่ "กดไปดูเลขบัญชี" แต่เป็น "กดไปดู QR"
-- เก็บชื่อเดิม pay_tab_acct ไว้ด้วย เพราะแถวที่เก็บมาก่อนหน้านี้ใช้ชื่อนั้น

alter table public.events drop constraint if exists events_name_chk;
alter table public.events add  constraint events_name_chk
  check (name in ('site_view','checkout','pay_view','pay_tab_acct','pay_tab_qr'));
