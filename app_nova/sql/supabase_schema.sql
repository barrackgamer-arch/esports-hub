-- ---------------------------------------------------------------
-- Esports Hub: player requests and scrims on Supabase
--
-- Every row belongs to `auth.uid()`, so a player only ever reads or
-- writes their own data. Run this once in the SQL editor.
-- ---------------------------------------------------------------

create table if not exists public.play_requests (
    id uuid primary key default gen_random_uuid(),
    player_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    game text not null check (game in ('pes', 'cod', 'pubg', 'more')),
    player text not null,
    note text,
    status text not null default 'queued' check (status in ('queued', 'accepted', 'closed')),
    created_at timestamptz not null default now()
);

create table if not exists public.scrims (
    id uuid primary key default gen_random_uuid(),
    host_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    title text not null,
    game text not null check (game in ('pes', 'cod', 'pubg', 'more')),
    format text not null check (format in ('1v1', 'duo', 'squad', 'cup')),
    slots integer not null default 4 check (slots between 2 and 32),
    starts_at text,
    created_at timestamptz not null default now()
);

alter table public.play_requests enable row level security;
alter table public.scrims enable row level security;

create policy "own play requests" on public.play_requests
    for all using (player_id = auth.uid()) with check (player_id = auth.uid());

-- Players may read every scrim so they can join one, but only edit their own.
create policy "read scrims" on public.scrims
    for select using (true);

create policy "insert own scrims" on public.scrims
    for insert with check (host_id = auth.uid());

create policy "update own scrims" on public.scrims
    for update using (host_id = auth.uid()) with check (host_id = auth.uid());

create policy "delete own scrims" on public.scrims
    for delete using (host_id = auth.uid());

create index if not exists play_requests_player_idx on public.play_requests (player_id, created_at desc);
create index if not exists scrims_host_idx on public.scrims (host_id, created_at desc);
