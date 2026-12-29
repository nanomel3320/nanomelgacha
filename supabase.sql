-- ボカロP作曲ガチャガチャ：プレイ記録の保存先
-- Supabase の「SQL Editor」に貼って実行する。
-- 最後の行の 'admin@example.com' を、管理者アカウントのメールアドレスに書き換えてから実行すること。

create table if not exists public.saves (
  user_id    uuid primary key references auth.users(id) on delete cascade,
  name       text not null check (char_length(btrim(name)) between 1 and 20),
  data       jsonb not null check (pg_column_size(data) < 300000),
  updated_at timestamptz not null default now()
);

alter table public.saves enable row level security;

-- 新しいSupabaseのプロジェクトでは、表を作っただけでは使う権限が付かないことがある
-- （「permission denied for table saves」と出るときはこれが原因）
grant usage on schema public to authenticated;
grant select, insert, update, delete on public.saves to authenticated;

-- プレイヤー（匿名ログイン）は、自分の行だけを作成・更新・読み取り・削除できる
create policy "player insert own" on public.saves for insert to authenticated
  with check (auth.uid() = user_id);
create policy "player update own" on public.saves for update to authenticated
  using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "player select own" on public.saves for select to authenticated
  using (auth.uid() = user_id);
create policy "player delete own" on public.saves for delete to authenticated
  using (auth.uid() = user_id);

-- 管理者は全員分を読み取れる（書き換えはできない）
create policy "admin select all" on public.saves for select to authenticated
  using ((auth.jwt() ->> 'email') = 'admin@example.com');

-- すでに古い版でテーブルを作っていた場合は、上の create table の代わりに次の1行を実行する
-- alter table public.saves alter column name set not null;
