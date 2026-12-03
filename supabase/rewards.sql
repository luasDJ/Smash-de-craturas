create table if not exists public.player_progress (
  user_id uuid primary key references auth.users (id) on delete cascade,
  gems bigint not null default 0 check (gems >= 0),
  unlocked_characters text[] not null default array['fox', 'otter']::text[],
  completed_matches integer not null default 0 check (completed_matches >= 0),
  updated_at timestamptz not null default now()
);

create table if not exists public.reward_matches (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  mode text not null check (mode in ('vs', 'tag', 'surv', 'boss', 'volley')),
  started_at timestamptz not null default now(),
  finished_at timestamptz
);

alter table public.player_progress enable row level security;
alter table public.reward_matches enable row level security;

revoke all on public.player_progress from anon, authenticated;
revoke all on public.reward_matches from anon, authenticated;

create or replace function public.get_player_progress()
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  progress public.player_progress%rowtype;
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;

  insert into public.player_progress (user_id)
  values (current_user_id)
  on conflict (user_id) do nothing;

  select * into progress
  from public.player_progress
  where user_id = current_user_id;

  return jsonb_build_object(
    'gems', progress.gems,
    'unlocked_characters', progress.unlocked_characters,
    'completed_matches', progress.completed_matches
  );
end;
$$;

create or replace function public.start_reward_match(match_mode text)
returns uuid
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  new_match_id uuid;
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;
  if match_mode not in ('vs', 'tag', 'surv', 'boss', 'volley') then
    raise exception 'This game mode does not earn rewards';
  end if;

  insert into public.player_progress (user_id)
  values (current_user_id)
  on conflict (user_id) do nothing;

  insert into public.reward_matches (user_id, mode)
  values (current_user_id, match_mode)
  returning id into new_match_id;

  return new_match_id;
end;
$$;

create or replace function public.finish_reward_match(match_id uuid)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  claimed_match_id uuid;
  new_gems bigint;
  new_match_count integer;
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;

  update public.reward_matches
  set finished_at = clock_timestamp()
  where id = match_id
    and user_id = current_user_id
    and finished_at is null
    and started_at <= clock_timestamp() - interval '3 seconds'
  returning id into claimed_match_id;

  if claimed_match_id is null then
    raise exception 'Match is invalid, already claimed, or too short';
  end if;

  update public.player_progress
  set gems = gems + 30,
      completed_matches = completed_matches + 1,
      updated_at = clock_timestamp()
  where user_id = current_user_id
  returning gems, completed_matches into new_gems, new_match_count;

  return jsonb_build_object(
    'gems', new_gems,
    'completed_matches', new_match_count,
    'gems_awarded', 30
  );
end;
$$;

create or replace function public.buy_reward_pack()
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  progress public.player_progress%rowtype;
  pulled_character text;
  character_pool text[] := array[
    'fox', 'otter', 'plant', 'mouse', 'golem', 'bird', 'ghost', 'monkey',
    'steel', 'dragon', 'penguin', 'scorpion', 'armadillo', 'cat', 'fairy',
    'bat', 'crab', 'slime', 'beetle', 'wolf'
  ];
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;

  insert into public.player_progress (user_id)
  values (current_user_id)
  on conflict (user_id) do nothing;

  select * into progress
  from public.player_progress
  where user_id = current_user_id
  for update;

  if progress.gems < 100 then
    raise exception 'Not enough gems';
  end if;

  if random() < 0.25 then
    update public.player_progress
    set gems = gems - 50,
        updated_at = clock_timestamp()
    where user_id = current_user_id
    returning * into progress;

    return jsonb_build_object(
      'type', 'gems',
      'amount', 50,
      'reason', 'pack',
      'gems', progress.gems,
      'unlocked_characters', progress.unlocked_characters,
      'completed_matches', progress.completed_matches
    );
  end if;

  select pool.character_id into pulled_character
  from unnest(character_pool) as pool(character_id)
  order by random()
  limit 1;

  if pulled_character = any(progress.unlocked_characters) then
    update public.player_progress
    set gems = gems - 50,
        updated_at = clock_timestamp()
    where user_id = current_user_id
    returning * into progress;

    return jsonb_build_object(
      'type', 'gems',
      'amount', 50,
      'reason', 'duplicate',
      'character_id', pulled_character,
      'gems', progress.gems,
      'unlocked_characters', progress.unlocked_characters,
      'completed_matches', progress.completed_matches
    );
  end if;

  update public.player_progress
  set gems = gems - 100,
      unlocked_characters = array_append(unlocked_characters, pulled_character),
      updated_at = clock_timestamp()
  where user_id = current_user_id
  returning * into progress;

  return jsonb_build_object(
    'type', 'character',
    'character_id', pulled_character,
    'gems', progress.gems,
    'unlocked_characters', progress.unlocked_characters,
    'completed_matches', progress.completed_matches
  );
end;
$$;

revoke all on function public.get_player_progress() from public, anon;
revoke all on function public.start_reward_match(text) from public, anon;
revoke all on function public.finish_reward_match(uuid) from public, anon;
revoke all on function public.buy_reward_pack() from public, anon;

grant execute on function public.get_player_progress() to authenticated;
grant execute on function public.start_reward_match(text) to authenticated;
grant execute on function public.finish_reward_match(uuid) to authenticated;
grant execute on function public.buy_reward_pack() to authenticated;
