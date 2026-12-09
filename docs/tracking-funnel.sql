-- รายงานเส้นทางลูกค้า — รันใน Supabase SQL Editor
-- นับเป็น "คน" (visitor_id ไม่ซ้ำ) ไม่ใช่จำนวนครั้ง
-- ตัด localhost กับ pages.dev ออกแล้ว นับเฉพาะ coachtarnslide.com

-- ① วันนี้ (เวลาไทย)
with ev as (
  select distinct visitor_id, name from public.events
  where host like '%coachtarnslide.com'
    and (created_at at time zone 'Asia/Bangkok')::date = (now() at time zone 'Asia/Bangkok')::date
),
buy as (
  select distinct visitor_id from public.orders
  where status = 'verified' and visitor_id is not null
    and (created_at at time zone 'Asia/Bangkok')::date = (now() at time zone 'Asia/Bangkok')::date
)
select
  count(distinct case when name = 'site_view'    then visitor_id end) as "เข้าเว็บ",
  count(distinct case when name = 'checkout'     then visitor_id end) as "กดสั่งซื้อ",
  count(distinct case when name = 'pay_view'     then visitor_id end) as "เปิดหน้าโอน",
  count(distinct case when name = 'pay_tab_qr'   then visitor_id end) as "กดไปดู QR",
  (select count(*) from buy)                                          as "โอนจริง"
from ev;

-- ② ย้อนหลัง 7 วัน (เปลี่ยนเลขวันได้ที่ interval)
with ev as (
  select distinct visitor_id, name from public.events
  where host like '%coachtarnslide.com' and created_at >= now() - interval '7 days'
),
buy as (
  select distinct visitor_id from public.orders
  where status = 'verified' and visitor_id is not null and created_at >= now() - interval '7 days'
)
select
  count(distinct case when name = 'site_view'    then visitor_id end) as "เข้าเว็บ",
  count(distinct case when name = 'checkout'     then visitor_id end) as "กดสั่งซื้อ",
  count(distinct case when name = 'pay_view'     then visitor_id end) as "เปิดหน้าโอน",
  count(distinct case when name = 'pay_tab_qr'   then visitor_id end) as "กดไปดู QR",
  (select count(*) from buy)                                          as "โอนจริง"
from ev;

-- ③ คนที่เปิดหน้าโอน แยกเป็นสองกลุ่ม: อยู่กับเลขบัญชีเฉยๆ กับ กดไปดู QR
--    แต่ละกลุ่มสุดท้ายโอนจริงกี่คน  (หน้าโอนตั้งเลขบัญชีเป็นแท็บแรก QR เป็นแท็บสอง)
with v as (
  select visitor_id,
         bool_or(name = 'pay_tab_qr') as went_qr
  from public.events
  where host like '%coachtarnslide.com' and created_at >= now() - interval '7 days'
  group by visitor_id
  having bool_or(name = 'pay_view')
),
buy as (
  select distinct visitor_id from public.orders
  where status = 'verified' and visitor_id is not null and created_at >= now() - interval '7 days'
)
select
  case when v.went_qr then 'กดไปดู QR' else 'อยู่กับเลขบัญชี' end      as "กลุ่ม",
  count(*)                                                            as "เปิดหน้าโอน (คน)",
  count(buy.visitor_id)                                               as "โอนจริง (คน)",
  round(100.0 * count(buy.visitor_id) / nullif(count(*), 0), 1)        as "โอนจริง (%)"
from v left join buy on buy.visitor_id = v.visitor_id
group by 1 order by 1;

-- ④ เทียบก่อน/หลังสลับแท็บ (เลขบัญชีขึ้นก่อน QR) — รันหลังเก็บข้อมูล 3-5 วัน
--    จุดตัด: 9 ธ.ค. 2569 21:14 น. เวลาไทย คือเวลาที่เวอร์ชันเลขบัญชีขึ้นแท็บแรกบนเว็บจริง
--    หมายเหตุ: ช่วง "ก่อนเปลี่ยน" มีข้อมูลแค่ประมาณ 12 นาที (tracking เพิ่งเริ่มเก็บ 21:01 วันเดียวกัน)
--    ตัวเลขฝั่งก่อนเปลี่ยนจึงน้อยเกินสรุป ใช้ดูทิศทางเท่านั้น
with cut as (select timestamptz '2026-12-09 21:14+07' as t),
ev as (
  select e.visitor_id,
         case when e.created_at < cut.t then 'ก่อนเปลี่ยน (เจอ QR ก่อน)' else 'หลังเปลี่ยน (เจอเลขบัญชีก่อน)' end as ช่วง,
         e.name
  from public.events e cross join cut
  where e.host like '%coachtarnslide.com'
),
buy as (
  select o.visitor_id,
         case when o.created_at < cut.t then 'ก่อนเปลี่ยน (เจอ QR ก่อน)' else 'หลังเปลี่ยน (เจอเลขบัญชีก่อน)' end as ช่วง
  from public.orders o cross join cut
  where o.status = 'verified' and o.visitor_id is not null
)
select
  ev.ช่วง                                                                             as "ช่วง",
  count(distinct case when name = 'pay_view'     then visitor_id end)                 as "เปิดหน้าโอน (คน)",
  count(distinct case when name = 'pay_tab_qr'   then visitor_id end)                 as "กดไปแท็บ QR (คน)",
  count(distinct case when name = 'pay_tab_acct' then visitor_id end)                 as "กดไปแท็บเลขบัญชี (คน)",
  (select count(distinct b.visitor_id) from buy b where b.ช่วง = ev.ช่วง)              as "โอนสำเร็จ (คน)",
  round(100.0 * (select count(distinct b.visitor_id) from buy b where b.ช่วง = ev.ช่วง)
        / nullif(count(distinct case when name = 'pay_view' then visitor_id end), 0), 1) as "เปิดหน้าโอนแล้วโอนจริง (%)"
from ev group by ev.ช่วง order by 1;
