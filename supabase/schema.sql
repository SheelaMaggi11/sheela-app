create table if not exists public.audit_log (
 id bigint generated always as identity primary key,
 reviewer text not null,
 clause_number text not null,
 decision text not null,
 created_at timestamptz not null default now()
);
alter table public.audit_log enable row level security;
grant select, insert on public.audit_log to service_role;