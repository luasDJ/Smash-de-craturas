create table if not exists public.player_progress (
  user_id uuid primary key references auth.users (id) on delete cascade,
  gems bigint not null default 0 check (gems >= 0),
  unlocked_characters text[] not null default array['fox', 'otter']::text[],
  completed_matches integer not null default 0 check (completed_matches >= 0),
  updated_at timestamptz not null default now()
);

create table if not exists public.player_gem_potions (
  user_id uuid primary key references auth.users (id) on delete cascade,
  charges integer not null check (charges > 0),
  updated_at timestamptz not null default now()
);

create table if not exists public.global_gem_potion_campaigns (
  id bigint generated always as identity primary key,
  created_by uuid not null references auth.users (id),
  created_at timestamptz not null default now()
);

create table if not exists public.global_gem_potion_claims (
  campaign_id bigint not null references public.global_gem_potion_campaigns (id) on delete cascade,
  user_id uuid not null references auth.users (id) on delete cascade,
  claimed_at timestamptz not null default now(),
  primary key (campaign_id, user_id)
);

create index if not exists global_gem_potion_claims_user_campaign
  on public.global_gem_potion_claims (user_id, campaign_id);

create table if not exists public.admin_gem_potion_audit (
  id bigint generated always as identity primary key,
  admin_id uuid not null references auth.users (id) on delete cascade,
  target_user_id uuid references auth.users (id) on delete cascade,
  charges integer not null check (charges > 0),
  is_global boolean not null default false,
  created_at timestamptz not null default now()
);

create table if not exists public.reward_matches (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  mode text not null check (mode in ('vs', 'tag', 'surv', 'boss', 'volley')),
  started_at timestamptz not null default now(),
  finished_at timestamptz,
  replay_path text
);

create table if not exists public.competitive_profiles (
  user_id uuid primary key references auth.users (id) on delete cascade,
  points integer not null default 0 check (points >= 0),
  matches_played integer not null default 0 check (matches_played >= 0),
  updated_at timestamptz not null default now()
);

create table if not exists public.competitive_matches (
  id uuid primary key default gen_random_uuid(),
  host_id uuid not null references auth.users (id) on delete cascade,
  guest_id uuid not null references auth.users (id) on delete cascade,
  host_reported_winner uuid references auth.users (id) on delete set null,
  guest_reported_winner uuid references auth.users (id) on delete set null,
  result_status text not null default 'pending'
    check (result_status in ('pending', 'settled', 'disputed')),
  created_at timestamptz not null default now(),
  settled_at timestamptz,
  check (host_id <> guest_id),
  check (host_reported_winner is null or host_reported_winner in (host_id, guest_id)),
  check (guest_reported_winner is null or guest_reported_winner in (host_id, guest_id))
);

alter table public.reward_matches
  add column if not exists replay_path text;

create table if not exists public.game_admins (
  user_id uuid primary key references auth.users (id) on delete cascade,
  created_at timestamptz not null default now()
);

create table if not exists public.game_bug_finders (
  user_id uuid primary key references auth.users (id) on delete cascade,
  added_by uuid not null references auth.users (id),
  created_at timestamptz not null default now()
);

create table if not exists public.bug_reports (
  id uuid primary key default gen_random_uuid(),
  reporter_id uuid not null references auth.users (id) on delete cascade,
  title text not null check (char_length(title) between 3 and 120),
  details text not null check (char_length(details) between 10 and 4000),
  created_at timestamptz not null default now()
);

create table if not exists public.admin_reward_audit (
  id bigint generated always as identity primary key,
  admin_id uuid not null references auth.users (id) on delete cascade,
  target_id uuid not null references auth.users (id) on delete cascade,
  gems_added bigint not null check (gems_added >= 0),
  character_id text,
  created_at timestamptz not null default now()
);

create index if not exists reward_matches_user_finished
  on public.reward_matches (user_id, finished_at desc)
  where finished_at is not null;

create index if not exists bug_reports_created_at
  on public.bug_reports (created_at desc);

create table if not exists public.game_bans (
  user_id uuid primary key references auth.users (id) on delete cascade,
  admin_id uuid not null references auth.users (id),
  reason text not null check (char_length(reason) between 1 and 300),
  created_at timestamptz not null default now()
);

create table if not exists public.admin_ban_audit (
  id bigint generated always as identity primary key,
  admin_id uuid not null references auth.users (id) on delete cascade,
  target_id uuid not null references auth.users (id) on delete cascade,
  action text not null check (action in ('ban', 'unban')),
  reason text,
  created_at timestamptz not null default now()
);

create table if not exists public.admin_abuse_events (
  id uuid primary key default gen_random_uuid(),
  created_by uuid not null references auth.users (id),
  message text not null check (char_length(message) between 1 and 300),
  music_path text,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  ended_at timestamptz,
  ended_by uuid references auth.users (id)
);

create table if not exists public.website_block_status (
  id smallint primary key default 1 check (id = 1),
  is_blocked boolean not null default false,
  combat_blocked boolean not null default false,
  reason text not null default '',
  updated_by uuid references auth.users (id),
  updated_at timestamptz not null default now()
);

alter table public.website_block_status
  add column if not exists combat_blocked boolean not null default false;

insert into public.website_block_status (id)
values (1)
on conflict (id) do nothing;

create unique index if not exists admin_abuse_events_one_active
  on public.admin_abuse_events (active)
  where active;

alter table public.player_progress enable row level security;
alter table public.player_gem_potions enable row level security;
alter table public.global_gem_potion_campaigns enable row level security;
alter table public.global_gem_potion_claims enable row level security;
alter table public.admin_gem_potion_audit enable row level security;
alter table public.reward_matches enable row level security;
alter table public.competitive_profiles enable row level security;
alter table public.competitive_matches enable row level security;
alter table public.game_admins enable row level security;
alter table public.game_bug_finders enable row level security;
alter table public.bug_reports enable row level security;
alter table public.admin_reward_audit enable row level security;
alter table public.game_bans enable row level security;
alter table public.admin_ban_audit enable row level security;
alter table public.admin_abuse_events enable row level security;
alter table public.website_block_status enable row level security;

revoke all on public.player_progress from anon, authenticated;
revoke all on public.player_gem_potions from anon, authenticated;
revoke all on public.global_gem_potion_campaigns from anon, authenticated;
revoke all on public.global_gem_potion_claims from anon, authenticated;
revoke all on public.admin_gem_potion_audit from anon, authenticated;
revoke all on public.reward_matches from anon, authenticated;
revoke all on public.competitive_profiles from anon, authenticated;
revoke all on public.competitive_matches from anon, authenticated;
revoke all on public.game_admins from anon, authenticated;
revoke all on public.game_bug_finders from anon, authenticated;
revoke all on public.bug_reports from anon, authenticated;
revoke all on public.admin_reward_audit from anon, authenticated;
revoke all on public.game_bans from anon, authenticated;
revoke all on public.admin_ban_audit from anon, authenticated;
revoke all on public.admin_abuse_events from anon, authenticated;
revoke all on public.website_block_status from anon, authenticated;

create or replace function public.assert_game_not_banned()
returns void
language plpgsql
security definer
set search_path = public, pg_temp
as $$
begin
  if auth.uid() is null then
    raise exception 'Authentication required';
  end if;
  if exists (
    select 1 from public.game_bans where user_id = auth.uid()
  ) then
    raise exception 'This account is banned';
  end if;
  if exists (
    select 1
    from public.website_block_status
    where id = 1 and is_blocked
  ) and not exists (
    select 1
    from public.game_admins
    where user_id = auth.uid()
      and not exists (
        select 1 from public.game_bans where user_id = auth.uid()
      )
  ) then
    raise exception 'Website blocked: %', (
      select reason from public.website_block_status where id = 1
    );
  end if;
end;
$$;

create or replace function public.is_game_banned()
returns boolean
language sql
security definer
set search_path = public, pg_temp
as $$
  select exists (
    select 1 from public.game_bans where user_id = auth.uid()
  );
$$;

create or replace function public.get_player_progress()
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  progress public.player_progress%rowtype;
  available_potions integer;
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;
  perform public.assert_game_not_banned();

  insert into public.player_progress (user_id)
  values (current_user_id)
  on conflict (user_id) do nothing;

  select * into progress
  from public.player_progress
  where user_id = current_user_id;

  select
    coalesce((select charges from public.player_gem_potions where user_id = current_user_id), 0)
    + (select count(*)::integer
       from public.global_gem_potion_campaigns campaign
       where not exists (
         select 1
         from public.global_gem_potion_claims claim
         where claim.campaign_id = campaign.id
           and claim.user_id = current_user_id
       ))
  into available_potions;

  return jsonb_build_object(
    'gems', progress.gems,
    'unlocked_characters', progress.unlocked_characters,
    'completed_matches', progress.completed_matches,
    'gem_potions', available_potions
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
  perform public.assert_game_not_banned();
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
  global_campaign_id bigint;
  remaining_potions integer;
  reward_gems bigint := 30;
  potion_used boolean := false;
  new_gems bigint;
  new_match_count integer;
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;
  perform public.assert_game_not_banned();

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

  perform 1
  from public.player_progress
  where user_id = current_user_id
  for update;

  select campaign.id
  into global_campaign_id
  from public.global_gem_potion_campaigns campaign
  where not exists (
    select 1
    from public.global_gem_potion_claims claim
    where claim.campaign_id = campaign.id
      and claim.user_id = current_user_id
  )
  order by campaign.created_at, campaign.id
  limit 1;

  if global_campaign_id is not null then
    insert into public.global_gem_potion_claims (campaign_id, user_id)
    values (global_campaign_id, current_user_id);
    potion_used := true;
  else
    update public.player_gem_potions
    set charges = charges - 1,
        updated_at = clock_timestamp()
    where user_id = current_user_id
      and charges > 1;
    potion_used := found;
    if not potion_used then
      delete from public.player_gem_potions
      where user_id = current_user_id
        and charges = 1;
      potion_used := found;
    end if;
  end if;

  if potion_used then
    reward_gems := 60;
  end if;

  update public.player_progress
  set gems = gems + reward_gems,
      completed_matches = completed_matches + 1,
      updated_at = clock_timestamp()
  where user_id = current_user_id
  returning gems, completed_matches into new_gems, new_match_count;

  select
    coalesce((select charges from public.player_gem_potions where user_id = current_user_id), 0)
    + (select count(*)::integer
       from public.global_gem_potion_campaigns campaign
       where not exists (
         select 1
         from public.global_gem_potion_claims claim
         where claim.campaign_id = campaign.id
           and claim.user_id = current_user_id
       ))
  into remaining_potions;

  return jsonb_build_object(
    'gems', new_gems,
    'completed_matches', new_match_count,
    'gems_awarded', reward_gems,
    'gem_potions', remaining_potions,
    'potion_used', potion_used
  );
end;
$$;

create or replace function public.get_player_match_history()
returns table (
  match_id uuid,
  mode text,
  started_at timestamptz,
  finished_at timestamptz,
  replay_path text
)
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;
  perform public.assert_game_not_banned();

  return query
  select match_row.id, match_row.mode, match_row.started_at,
         match_row.finished_at, match_row.replay_path
  from public.reward_matches as match_row
  where match_row.user_id = current_user_id
    and match_row.finished_at is not null
  order by match_row.finished_at desc
  limit 30;
end;
$$;

create or replace function public.register_reward_match_replay(p_match_id uuid)
returns text
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  saved_path text;
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;
  perform public.assert_game_not_banned();

  update public.reward_matches as match_row
  set replay_path = current_user_id::text || '/' || match_row.id::text || '.webm'
  where match_row.id = p_match_id
    and match_row.user_id = current_user_id
    and match_row.finished_at is not null
  returning match_row.replay_path into saved_path;

  if saved_path is null then
    raise exception 'Finished match not found';
  end if;
  return saved_path;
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
    'bat', 'crab', 'slime', 'beetle', 'wolf', 'turtle', 'moth', 'mushroom',
    'manta', 'geode', 'emberling', 'reef', 'owl', 'cactus', 'mole',
    'cloud', 'lantern', 'trunk', 'prism', 'jellyfish', 'bee', 'komodo',
    'robot', 'mummy', 'koala', 'narwhal', 'shell', 'dragonfly', 'moss',
    'comet'
  ];
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;
  perform public.assert_game_not_banned();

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

create or replace function public.is_game_admin()
returns boolean
language sql
security definer
set search_path = public, pg_temp
as $$
  select exists (
    select 1
    from public.game_admins
    where user_id = auth.uid()
      and not exists (
        select 1 from public.game_bans where user_id = auth.uid()
      )
  );
$$;

create or replace function public.is_game_bug_finder()
returns boolean
language sql
security definer
set search_path = public, pg_temp
as $$
  select public.is_game_admin() or exists (
    select 1
    from public.game_bug_finders
    where user_id = auth.uid()
      and not exists (
        select 1 from public.game_bans where user_id = auth.uid()
      )
  );
$$;

create or replace function public.set_game_bug_finder(
  p_target_email text,
  p_enabled boolean
)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  target_user_id uuid;
  target_email text;
begin
  if current_user_id is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;
  if nullif(btrim(p_target_email), '') is null or p_enabled is null then
    raise exception 'An email and role action are required';
  end if;

  select account.id, account.email
  into target_user_id, target_email
  from auth.users as account
  where lower(account.email) = lower(btrim(p_target_email))
  limit 1;

  if target_user_id is null then
    raise exception 'No registered account found for this email';
  end if;

  if p_enabled then
    insert into public.game_bug_finders (user_id, added_by)
    values (target_user_id, current_user_id)
    on conflict (user_id) do nothing;
  else
    delete from public.game_bug_finders
    where user_id = target_user_id;
  end if;

  return jsonb_build_object(
    'target_email', target_email,
    'is_bug_finder', p_enabled
  );
end;
$$;

create or replace function public.submit_bug_report(
  p_title text,
  p_details text
)
returns uuid
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  new_report_id uuid;
begin
  if current_user_id is null or not public.is_game_bug_finder() then
    raise exception 'Bug Finder access required';
  end if;
  perform public.assert_game_not_banned();
  if char_length(btrim(coalesce(p_title, ''))) not between 3 and 120 then
    raise exception 'Bug title must contain between 3 and 120 characters';
  end if;
  if char_length(btrim(coalesce(p_details, ''))) not between 10 and 4000 then
    raise exception 'Bug details must contain between 10 and 4000 characters';
  end if;

  insert into public.bug_reports (reporter_id, title, details)
  values (current_user_id, btrim(p_title), btrim(p_details))
  returning id into new_report_id;

  return new_report_id;
end;
$$;

create or replace function public.get_admin_bug_reports()
returns table (
  report_id uuid,
  reporter_email text,
  title text,
  details text,
  created_at timestamptz
)
language plpgsql
security definer
set search_path = public, pg_temp
as $$
begin
  if auth.uid() is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;

  return query
  select report.id, account.email::text, report.title, report.details, report.created_at
  from public.bug_reports as report
  join auth.users as account on account.id = report.reporter_id
  order by report.created_at desc
  limit 100;
end;
$$;

create or replace function public.grant_player_gem_potions(
  p_target_emails text[],
  p_quantity integer,
  p_global boolean
)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  requested_count integer;
  matched_count integer;
  recipient record;
begin
  if current_user_id is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;
  perform public.assert_game_not_banned();
  if p_quantity is null or p_quantity not between 1 and 100 then
    raise exception 'Potion quantity must be between 1 and 100';
  end if;
  if p_global is null then
    raise exception 'Choose global or specific recipients';
  end if;

  if p_global then
    if cardinality(coalesce(p_target_emails, array[]::text[])) <> 0 then
      raise exception 'Global grants must not include target emails';
    end if;

    insert into public.global_gem_potion_campaigns (created_by)
    select current_user_id
    from generate_series(1, p_quantity);

    insert into public.admin_gem_potion_audit (admin_id, charges, is_global)
    values (current_user_id, p_quantity, true);

    return jsonb_build_object(
      'is_global', true,
      'charges_per_player', p_quantity
    );
  end if;

  if p_target_emails is null or cardinality(p_target_emails) not between 1 and 100 then
    raise exception 'Choose between 1 and 100 email addresses';
  end if;
  if exists (
    select 1
    from unnest(p_target_emails) as email_input(email)
    where nullif(btrim(email_input.email), '') is null
  ) then
    raise exception 'Email addresses cannot be empty';
  end if;

  select count(distinct lower(btrim(email_input.email)))::integer
  into requested_count
  from unnest(p_target_emails) as email_input(email);

  select count(distinct target.id)::integer
  into matched_count
  from unnest(p_target_emails) as email_input(email)
  join auth.users as target
    on lower(target.email) = lower(btrim(email_input.email));

  if requested_count <> matched_count then
    raise exception 'One or more email addresses do not belong to registered accounts';
  end if;

  for recipient in
    select distinct target.id, target.email
    from unnest(p_target_emails) as email_input(email)
    join auth.users as target
      on lower(target.email) = lower(btrim(email_input.email))
  loop
    insert into public.player_gem_potions as potion (user_id, charges)
    values (recipient.id, p_quantity)
    on conflict (user_id) do update
      set charges = potion.charges + excluded.charges,
          updated_at = clock_timestamp();

    insert into public.admin_gem_potion_audit (
      admin_id, target_user_id, charges, is_global
    )
    values (current_user_id, recipient.id, p_quantity, false);
  end loop;

  return jsonb_build_object(
    'is_global', false,
    'recipients', matched_count,
    'charges_per_player', p_quantity
  );
end;
$$;

create or replace function public.grant_player_rewards(
  p_target_email text,
  p_gems_to_add bigint,
  p_character_id text
)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  target_user_id uuid;
  target_email text;
  effective_gems bigint := coalesce(p_gems_to_add, 0);
  target_progress public.player_progress%rowtype;
  character_added text := null;
  allowed_characters text[] := array[
    'fox', 'otter', 'plant', 'mouse', 'golem', 'bird', 'ghost', 'monkey',
    'steel', 'dragon', 'penguin', 'scorpion', 'armadillo', 'cat', 'fairy',
    'bat', 'crab', 'slime', 'beetle', 'wolf', 'turtle', 'moth', 'mushroom',
    'manta', 'geode', 'emberling', 'reef', 'owl', 'cactus', 'mole',
    'cloud', 'lantern', 'trunk', 'prism', 'jellyfish', 'bee', 'komodo',
    'robot', 'mummy', 'koala', 'narwhal', 'shell', 'dragonfly', 'moss',
    'comet'
  ];
begin
  if current_user_id is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;
  perform public.assert_game_not_banned();
  if p_target_email is null or btrim(p_target_email) = '' then
    raise exception 'Target email is required';
  end if;
  if effective_gems < 0 or effective_gems > 100000 then
    raise exception 'Gem amount must be between 0 and 100000';
  end if;
  if p_character_id is not null and not (p_character_id = any(allowed_characters)) then
    raise exception 'Invalid character';
  end if;
  if effective_gems = 0 and p_character_id is null then
    raise exception 'Choose gems, a character, or both';
  end if;

  select u.id, u.email
  into target_user_id, target_email
  from auth.users as u
  where lower(u.email) = lower(btrim(p_target_email))
  limit 1;

  if target_user_id is null then
    raise exception 'No registered account found for this email';
  end if;

  insert into public.player_progress (user_id)
  values (target_user_id)
  on conflict (user_id) do nothing;

  select * into target_progress
  from public.player_progress
  where user_id = target_user_id
  for update;

  if p_character_id is not null
     and not (p_character_id = any(target_progress.unlocked_characters)) then
    target_progress.unlocked_characters :=
      array_append(target_progress.unlocked_characters, p_character_id);
    character_added := p_character_id;
  end if;

  update public.player_progress
  set gems = gems + effective_gems,
      unlocked_characters = target_progress.unlocked_characters,
      updated_at = clock_timestamp()
  where user_id = target_user_id
  returning * into target_progress;

  insert into public.admin_reward_audit (
    admin_id, target_id, gems_added, character_id
  )
  values (
    current_user_id, target_user_id, effective_gems, character_added
  );

  return jsonb_build_object(
    'target_email', target_email,
    'gems', target_progress.gems,
    'completed_matches', target_progress.completed_matches,
    'unlocked_characters', target_progress.unlocked_characters,
    'gems_added', effective_gems,
    'character_added', character_added
  );
end;
$$;

create or replace function public.set_player_ban(
  p_target_email text,
  p_banned boolean,
  p_reason text default ''
)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  target_user_id uuid;
  target_email text;
  ban_reason text := btrim(coalesce(p_reason, ''));
begin
  if current_user_id is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;
  perform public.assert_game_not_banned();
  if p_target_email is null or btrim(p_target_email) = '' then
    raise exception 'Target email is required';
  end if;
  if p_banned is null then
    raise exception 'Choose whether to ban or unban the account';
  end if;
  if p_banned and char_length(ban_reason) not between 1 and 300 then
    raise exception 'A ban reason of up to 300 characters is required';
  end if;

  select u.id, u.email
  into target_user_id, target_email
  from auth.users as u
  where lower(u.email) = lower(btrim(p_target_email))
  limit 1;

  if target_user_id is null then
    raise exception 'No registered account found for this email';
  end if;
  if target_user_id = current_user_id then
    raise exception 'You cannot ban your own administrator account';
  end if;
  if exists (
    select 1 from public.game_admins where user_id = target_user_id
  ) then
    raise exception 'Administrator accounts cannot be banned here';
  end if;

  if p_banned then
    insert into public.game_bans (user_id, admin_id, reason)
    values (target_user_id, current_user_id, ban_reason)
    on conflict (user_id) do update
      set admin_id = excluded.admin_id,
          reason = excluded.reason,
          created_at = clock_timestamp();
  else
    delete from public.game_bans where user_id = target_user_id;
  end if;

  insert into public.admin_ban_audit (admin_id, target_id, action, reason)
  values (
    current_user_id,
    target_user_id,
    case when p_banned then 'ban' else 'unban' end,
    case when p_banned then ban_reason else null end
  );

  return jsonb_build_object(
    'target_email', target_email,
    'banned', p_banned,
    'reason', case when p_banned then ban_reason else null end
  );
end;
$$;

create or replace function public.create_admin_abuse(
  p_message text,
  p_music_path text default null
)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  new_event public.admin_abuse_events%rowtype;
  event_message text := btrim(coalesce(p_message, ''));
  retained_music_path text;
begin
  if current_user_id is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;
  perform public.assert_game_not_banned();
  if char_length(event_message) not between 1 and 300 then
    raise exception 'Message must contain between 1 and 300 characters';
  end if;
  if p_music_path is not null and (
    char_length(p_music_path) > 500
    or p_music_path not like 'admin-abuse/' || current_user_id::text || '/%'
  ) then
    raise exception 'Invalid music upload path';
  end if;

  select music_path
  into retained_music_path
  from public.admin_abuse_events
  where active
  limit 1;

  update public.admin_abuse_events
  set message = event_message,
      music_path = coalesce(p_music_path, retained_music_path),
      created_by = current_user_id
  where active
  returning * into new_event;

  if not found then
    insert into public.admin_abuse_events (created_by, message, music_path)
    values (current_user_id, event_message, p_music_path)
    returning * into new_event;
  end if;

  return jsonb_build_object(
    'id', new_event.id,
    'message', new_event.message,
    'music_path', new_event.music_path,
    'created_at', new_event.created_at
  );
end;
$$;

create or replace function public.end_admin_abuse()
returns void
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
begin
  if current_user_id is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;
  perform public.assert_game_not_banned();
  update public.admin_abuse_events
  set active = false, ended_at = clock_timestamp(), ended_by = current_user_id
  where active;
end;
$$;

create or replace function public.set_website_block(
  p_blocked boolean,
  p_reason text default ''
)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  block_reason text := btrim(coalesce(p_reason, ''));
begin
  if current_user_id is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;
  if p_blocked is null then
    raise exception 'Choose whether to block or unblock the website';
  end if;
  if p_blocked and char_length(block_reason) not between 1 and 300 then
    raise exception 'A block reason of up to 300 characters is required';
  end if;
  if not p_blocked then
    block_reason := '';
  end if;

  update public.website_block_status
  set is_blocked = p_blocked,
      reason = block_reason,
      updated_by = current_user_id,
      updated_at = clock_timestamp()
  where id = 1;

  return jsonb_build_object(
    'is_blocked', p_blocked,
    'reason', block_reason,
    'updated_at', clock_timestamp()
  );
end;
$$;

create or replace function public.set_combat_block(p_blocked boolean)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
begin
  if current_user_id is null or not public.is_game_admin() then
    raise exception 'Administrator access required';
  end if;
  if p_blocked is null then
    raise exception 'Choose whether to block or unblock combat';
  end if;

  update public.website_block_status
  set combat_blocked = p_blocked,
      updated_by = current_user_id,
      updated_at = clock_timestamp()
  where id = 1;

  return jsonb_build_object(
    'combat_blocked', p_blocked,
    'updated_at', clock_timestamp()
  );
end;
$$;

create or replace function public.get_competitive_profile()
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  profile public.competitive_profiles%rowtype;
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;
  perform public.assert_game_not_banned();

  insert into public.competitive_profiles (user_id)
  values (current_user_id)
  on conflict (user_id) do nothing;

  select * into profile
  from public.competitive_profiles
  where user_id = current_user_id;

  return jsonb_build_object(
    'points', profile.points,
    'matches_played', profile.matches_played
  );
end;
$$;

create or replace function public.get_competitive_leaderboard()
returns table (
  place bigint,
  user_id uuid,
  nickname text,
  points integer,
  matches_played integer
)
language plpgsql
security definer
set search_path = public, pg_temp
as $$
begin
  if auth.uid() is null then
    raise exception 'Authentication required';
  end if;
  perform public.assert_game_not_banned();

  return query
  select
    row_number() over (order by profile.points desc, profile.matches_played desc, profile.updated_at asc),
    profile.user_id,
    coalesce(nullif(btrim(user_record.raw_user_meta_data ->> 'nickname'), ''), 'Jugador'),
    profile.points,
    profile.matches_played
  from public.competitive_profiles profile
  join auth.users user_record on user_record.id = profile.user_id
  order by profile.points desc, profile.matches_played desc, profile.updated_at asc
  limit 50;
end;
$$;

create or replace function public.start_competitive_match(opponent_user_id uuid)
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
  perform public.assert_game_not_banned();
  if opponent_user_id is null or opponent_user_id = current_user_id then
    raise exception 'A different opponent is required';
  end if;

  insert into public.competitive_profiles (user_id)
  values (current_user_id), (opponent_user_id)
  on conflict (user_id) do nothing;

  insert into public.competitive_matches (host_id, guest_id)
  values (current_user_id, opponent_user_id)
  returning id into new_match_id;

  return new_match_id;
end;
$$;

create or replace function public.report_competitive_match_result(
  p_match_id uuid,
  p_winner_id uuid
)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  current_user_id uuid := auth.uid();
  match_record public.competitive_matches%rowtype;
begin
  if current_user_id is null then
    raise exception 'Authentication required';
  end if;
  perform public.assert_game_not_banned();
  if p_winner_id is null then
    raise exception 'A match winner is required';
  end if;

  select * into match_record
  from public.competitive_matches
  where id = p_match_id
  for update;

  if not found or current_user_id not in (match_record.host_id, match_record.guest_id) then
    raise exception 'Competitive match not found for this player';
  end if;
  if match_record.settled_at is not null then
    raise exception 'This competitive match already has a result';
  end if;
  if match_record.created_at > clock_timestamp() - interval '3 seconds' then
    raise exception 'Competitive match is too short';
  end if;
  if p_winner_id not in (match_record.host_id, match_record.guest_id) then
    raise exception 'Winner must be one of the players';
  end if;

  if current_user_id = match_record.host_id then
    if match_record.host_reported_winner is not null
      and match_record.host_reported_winner <> p_winner_id then
      raise exception 'This player already reported a different result';
    end if;
    update public.competitive_matches
    set host_reported_winner = p_winner_id
    where id = p_match_id;
  else
    if match_record.guest_reported_winner is not null
      and match_record.guest_reported_winner <> p_winner_id then
      raise exception 'This player already reported a different result';
    end if;
    update public.competitive_matches
    set guest_reported_winner = p_winner_id
    where id = p_match_id;
  end if;

  select * into match_record
  from public.competitive_matches
  where id = p_match_id;

  if match_record.host_reported_winner is null
    or match_record.guest_reported_winner is null then
    return jsonb_build_object('status', 'pending');
  end if;

  if match_record.host_reported_winner <> match_record.guest_reported_winner then
    update public.competitive_matches
    set result_status = 'disputed',
        settled_at = clock_timestamp()
    where id = p_match_id;
    return jsonb_build_object('status', 'disputed');
  end if;

  update public.competitive_profiles
  set points = points + case when user_id = p_winner_id then 25 else 10 end,
      matches_played = matches_played + 1,
      updated_at = clock_timestamp()
  where user_id in (match_record.host_id, match_record.guest_id);

  update public.competitive_matches
  set result_status = 'settled',
      settled_at = clock_timestamp()
  where id = p_match_id;

  return jsonb_build_object('status', 'settled');
end;
$$;

revoke all on function public.get_player_progress() from public, anon;
revoke all on function public.start_reward_match(text) from public, anon;
revoke all on function public.finish_reward_match(uuid) from public, anon;
revoke all on function public.get_competitive_profile() from public, anon;
revoke all on function public.get_competitive_leaderboard() from public, anon;
revoke all on function public.start_competitive_match(uuid) from public, anon;
revoke all on function public.report_competitive_match_result(uuid, uuid) from public, anon;
revoke all on function public.get_player_match_history() from public, anon;
revoke all on function public.register_reward_match_replay(uuid) from public, anon;
revoke all on function public.buy_reward_pack() from public, anon;
revoke all on function public.is_game_admin() from public, anon;
revoke all on function public.is_game_bug_finder() from public, anon;
revoke all on function public.set_game_bug_finder(text, boolean) from public, anon;
revoke all on function public.submit_bug_report(text, text) from public, anon;
revoke all on function public.get_admin_bug_reports() from public, anon;
revoke all on function public.grant_player_gem_potions(text[], integer, boolean) from public, anon;
revoke all on function public.grant_player_rewards(text, bigint, text) from public, anon;
revoke all on function public.assert_game_not_banned() from public, anon, authenticated;
revoke all on function public.is_game_banned() from public, anon;
revoke all on function public.set_player_ban(text, boolean, text) from public, anon;
revoke all on function public.create_admin_abuse(text, text) from public, anon;
revoke all on function public.end_admin_abuse() from public, anon;
revoke all on function public.set_website_block(boolean, text) from public, anon;
revoke all on function public.set_combat_block(boolean) from public, anon;

grant execute on function public.get_player_progress() to authenticated;
grant execute on function public.start_reward_match(text) to authenticated;
grant execute on function public.finish_reward_match(uuid) to authenticated;
grant execute on function public.get_competitive_profile() to authenticated;
grant execute on function public.get_competitive_leaderboard() to authenticated;
grant execute on function public.start_competitive_match(uuid) to authenticated;
grant execute on function public.report_competitive_match_result(uuid, uuid) to authenticated;
grant execute on function public.get_player_match_history() to authenticated;
grant execute on function public.register_reward_match_replay(uuid) to authenticated;
grant execute on function public.buy_reward_pack() to authenticated;
grant execute on function public.is_game_admin() to authenticated;
grant execute on function public.is_game_bug_finder() to authenticated;
grant execute on function public.set_game_bug_finder(text, boolean) to authenticated;
grant execute on function public.submit_bug_report(text, text) to authenticated;
grant execute on function public.get_admin_bug_reports() to authenticated;
grant execute on function public.grant_player_gem_potions(text[], integer, boolean) to authenticated;
grant execute on function public.grant_player_rewards(text, bigint, text) to authenticated;
grant execute on function public.is_game_banned() to authenticated;
grant execute on function public.set_player_ban(text, boolean, text) to authenticated;
grant execute on function public.create_admin_abuse(text, text) to authenticated;
grant execute on function public.end_admin_abuse() to authenticated;
grant execute on function public.set_website_block(boolean, text) to authenticated;
grant execute on function public.set_combat_block(boolean) to authenticated;

grant select on public.admin_abuse_events to authenticated;
drop policy if exists "Players can read active admin abuse events" on public.admin_abuse_events;
create policy "Players can read active admin abuse events"
  on public.admin_abuse_events for select to authenticated
  using (active);

grant select on public.game_bans to authenticated;
drop policy if exists "Players can read their own ban status" on public.game_bans;
create policy "Players can read their own ban status"
  on public.game_bans for select to authenticated
  using (user_id = auth.uid());

grant select on public.website_block_status to anon, authenticated;
drop policy if exists "Anyone can read website block status" on public.website_block_status;
create policy "Anyone can read website block status"
  on public.website_block_status for select to anon, authenticated
  using (id = 1);

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'admin-abuse-music',
  'admin-abuse-music',
  true,
  10485760,
  array['audio/mpeg', 'audio/ogg', 'audio/wav', 'audio/mp4']
)
on conflict (id) do update
set public = excluded.public,
    file_size_limit = excluded.file_size_limit,
    allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "Anyone can listen to admin abuse music" on storage.objects;
create policy "Anyone can listen to admin abuse music"
  on storage.objects for select to anon, authenticated
  using (bucket_id = 'admin-abuse-music');

drop policy if exists "Game admins can upload admin abuse music" on storage.objects;
create policy "Game admins can upload admin abuse music"
  on storage.objects for insert to authenticated
  with check (
    bucket_id = 'admin-abuse-music'
    and (storage.foldername(name))[1] = 'admin-abuse'
    and (storage.foldername(name))[2] = auth.uid()::text
    and public.is_game_admin()
  );

drop policy if exists "Game admins can remove their own admin abuse music" on storage.objects;
create policy "Game admins can remove their own admin abuse music"
  on storage.objects for delete to authenticated
  using (
    bucket_id = 'admin-abuse-music'
    and (storage.foldername(name))[1] = 'admin-abuse'
    and (storage.foldername(name))[2] = auth.uid()::text
    and public.is_game_admin()
  );

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'match-replays',
  'match-replays',
  false,
  52428800,
  array['video/webm']
)
on conflict (id) do update
set public = excluded.public,
    file_size_limit = excluded.file_size_limit,
    allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "Players can read their own match replays" on storage.objects;
create policy "Players can read their own match replays"
  on storage.objects for select to authenticated
  using (
    bucket_id = 'match-replays'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

drop policy if exists "Players can upload their own match replays" on storage.objects;
create policy "Players can upload their own match replays"
  on storage.objects for insert to authenticated
  with check (
    bucket_id = 'match-replays'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

drop policy if exists "Players can remove their own match replays" on storage.objects;
create policy "Players can remove their own match replays"
  on storage.objects for delete to authenticated
  using (
    bucket_id = 'match-replays'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

do $$
begin
  if not exists (
    select 1
    from pg_publication_tables
    where pubname = 'supabase_realtime'
      and schemaname = 'public'
      and tablename = 'admin_abuse_events'
  ) then
    execute 'alter publication supabase_realtime add table public.admin_abuse_events';
  end if;
  if not exists (
    select 1
    from pg_publication_tables
    where pubname = 'supabase_realtime'
      and schemaname = 'public'
      and tablename = 'game_bans'
  ) then
    execute 'alter publication supabase_realtime add table public.game_bans';
  end if;
  if not exists (
    select 1
    from pg_publication_tables
    where pubname = 'supabase_realtime'
      and schemaname = 'public'
      and tablename = 'website_block_status'
  ) then
    execute 'alter publication supabase_realtime add table public.website_block_status';
  end if;
end;
$$;
