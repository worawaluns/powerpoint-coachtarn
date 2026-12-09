-- ติดตามเส้นทางลูกค้า: เข้าเว็บ -> กดสั่งซื้อ -> เปิดหน้าโอน -> สลับไปแท็บเลขบัญชี -> โอนจริง
--
-- id ผู้เข้าชม (visitor_id) สุ่มครั้งเดียวเก็บใน localStorage ของเครื่องลูกค้า
-- ทั้งตาราง events และ orders เก็บ id เดียวกัน จะได้รู้ว่าคนที่กดดูเลขบัญชีสุดท้ายโอนจริงกี่คน
-- ไม่เก็บ IP ไม่เก็บ user agent

alter table public.orders add column if not exists visitor_id text;
create index if not exists idx_orders_visitor_id on public.orders (visitor_id);

create table if not exists public.events (
  id         bigserial primary key,
  visitor_id text        not null,
  name       text        not null,
  host       text,
  created_at timestamptz not null default now(),
  -- จำกัดชื่อ event ไว้เท่าที่ใช้จริง กันคนยิงขยะเข้ามาทาง anon key
  constraint events_name_chk check (name in ('site_view','checkout','pay_view','pay_tab_acct'))
);

create index if not exists idx_events_name_created on public.events (name, created_at desc);
create index if not exists idx_events_visitor on public.events (visitor_id);

alter table public.events enable row level security;

-- เบราว์เซอร์ลูกค้าเขียนได้อย่างเดียว อ่านไม่ได้ แก้ไม่ได้ ลบไม่ได้
drop policy if exists "events insert from site" on public.events;
create policy "events insert from site" on public.events
  for insert to anon, authenticated with check (true);

grant insert on public.events to anon, authenticated, service_role;
grant select, update, delete on public.events to service_role;
grant usage, select on sequence public.events_id_seq to anon, authenticated, service_role;
