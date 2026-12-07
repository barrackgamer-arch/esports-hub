-- ---------------------------------------------------------------
-- Esports Hub: player requests and scrims on Supabase
--
-- Every row belongs to auth.uid(), so a player only writes their own
-- data. Scrims are readable by everyone so players can join a room.
--
--   psql "postgresql://postgres:PASSWORD@db.kekbchzsygdwmdtjbhlp.supabase.co:5432/postgres" \
--        -f app_nova/sql/supabase_schema.sql
-- ---------------------------------------------------------------

create extension if not exists pgcrypto;

-- Play requests: one player asking another for a match.
create table if not exists public.play_requests (
    id uuid primary key default gen_random_uuid(),
    player_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    game text not null,
    player text not null check (char_length(player) between 1 and 40),
    note text check (note is null or char_length(note) <= 240),
    status text not null default 'queued',
    created_at timestamptz not null default now()
);

-- Scrims: small hosted rooms, readable by every signed in player.
create table if not exists public.scrims (
    id uuid primary key default gen_random_uuid(),
    host_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
    title text not null check (char_length(title) between 1 and 60),
    game text not null,
    format text not null,
    slots integer not null default 4 check (slots between 2 and 32),
    starts_at text,
    created_at timestamptz not null default now()
);

-- Players: the public half of a hub profile, readable by everyone.
create table if not exists public.players (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null unique default auth.uid() references auth.users (id) on delete cascade,
    username text not null check (char_length(username) between 1 and 20),
    game text not null default 'OTHER',
    bio text,
    updated_at timestamptz not null default now()
);

alter table public.play_requests enable row level security;
alter table public.scrims enable row level security;
alter table public.players enable row level security;

drop policy if exists "own play requests" on public.play_requests;
create policy "own play requests" on public.play_requests
    for all using (player_id = auth.uid()) with check (player_id = auth.uid());

drop policy if exists "read scrims" on public.scrims;
create policy "read scrims" on public.scrims
    for select using (true);

drop policy if exists "insert own scrims" on public.scrims;
create policy "insert own scrims" on public.scrims
    for insert with check (host_id = auth.uid());

drop policy if exists "update own scrims" on public.scrims;
create policy "update own scrims" on public.scrims
    for update using (host_id = auth.uid()) with check (host_id = auth.uid());

drop policy if exists "delete own scrims" on public.scrims;
create policy "delete own scrims" on public.scrims
    for delete using (host_id = auth.uid());

drop policy if exists "read players" on public.players;
create policy "read players" on public.players
    for select using (true);

drop policy if exists "own player row" on public.players;
create policy "own player row" on public.players
    for all using (user_id = auth.uid()) with check (user_id = auth.uid());

create index if not exists play_requests_player_idx on public.play_requests (player_id, created_at desc);
create index if not exists scrims_host_idx on public.scrims (host_id, created_at desc);
create index if not exists players_game_idx on public.players (game);
