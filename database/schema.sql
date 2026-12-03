-- =====================================================================
-- Diário de Bordo - TCC  |  Schema + RLS (pode ser executado mais de uma vez)
-- Cole tudo no Supabase: SQL Editor -> New query -> Run
-- =====================================================================

-- ---------- 1) TABELAS (3 tabelas relacionadas) ----------------------
create table if not exists public.perfis (
    id             bigint generated always as identity primary key,
    user_id        uuid not null unique default auth.uid()
                   references auth.users (id) on delete cascade,
    nome           text not null check (char_length(nome) between 2 and 60),
    titulo_projeto text not null default '' check (char_length(titulo_projeto) <= 120),
    criado_em      timestamptz not null default now()
);

create table if not exists public.etapas (
    id        bigint generated always as identity primary key,
    user_id   uuid not null default auth.uid()
              references auth.users (id) on delete cascade,
    titulo    text not null check (char_length(titulo) between 3 and 60),
    peso_nota integer not null default 0 check (peso_nota between 0 and 100),
    criado_em timestamptz not null default now()
);

create table if not exists public.atividades_tcc (
    id           bigint generated always as identity primary key,
    user_id      uuid not null default auth.uid()
                 references auth.users (id) on delete cascade,
    etapa_id     bigint not null references public.etapas (id) on delete cascade,
    descricao    text not null check (char_length(descricao) between 3 and 150),
    horas_gastas numeric(7, 2) not null default 0 check (horas_gastas > 0 and horas_gastas <= 500),
    status       text not null default 'Pendente'
                 check (status in ('Pendente', 'Em andamento', 'Concluído')),
    criado_em    timestamptz not null default now()
);

create index if not exists idx_etapas_user      on public.etapas (user_id);
create index if not exists idx_atividades_user  on public.atividades_tcc (user_id);
create index if not exists idx_atividades_etapa on public.atividades_tcc (etapa_id);

-- ---------- 2) RLS ATIVADO EM TODAS AS TABELAS -----------------------
alter table public.perfis         enable row level security;
alter table public.etapas         enable row level security;
alter table public.atividades_tcc enable row level security;

-- Só usuários logados (role "authenticated") acessam as tabelas; "anon" não.
revoke all on public.perfis, public.etapas, public.atividades_tcc from anon;
grant select, insert, update, delete
    on public.perfis, public.etapas, public.atividades_tcc to authenticated;

-- ---------- 3) POLÍTICAS: cada usuário só mexe nos próprios dados ----
-- perfis
drop policy if exists "perfis_select" on public.perfis;
drop policy if exists "perfis_insert" on public.perfis;
drop policy if exists "perfis_update" on public.perfis;
drop policy if exists "perfis_delete" on public.perfis;
create policy "perfis_select" on public.perfis for select to authenticated
    using (auth.uid() = user_id);
create policy "perfis_insert" on public.perfis for insert to authenticated
    with check (auth.uid() = user_id);
create policy "perfis_update" on public.perfis for update to authenticated
    using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "perfis_delete" on public.perfis for delete to authenticated
    using (auth.uid() = user_id);

-- etapas
drop policy if exists "etapas_select" on public.etapas;
drop policy if exists "etapas_insert" on public.etapas;
drop policy if exists "etapas_update" on public.etapas;
drop policy if exists "etapas_delete" on public.etapas;
create policy "etapas_select" on public.etapas for select to authenticated
    using (auth.uid() = user_id);
create policy "etapas_insert" on public.etapas for insert to authenticated
    with check (auth.uid() = user_id);
create policy "etapas_update" on public.etapas for update to authenticated
    using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "etapas_delete" on public.etapas for delete to authenticated
    using (auth.uid() = user_id);

-- atividades_tcc (além do user_id, a etapa escolhida também precisa ser do próprio usuário)
drop policy if exists "atividades_select" on public.atividades_tcc;
drop policy if exists "atividades_insert" on public.atividades_tcc;
drop policy if exists "atividades_update" on public.atividades_tcc;
drop policy if exists "atividades_delete" on public.atividades_tcc;
create policy "atividades_select" on public.atividades_tcc for select to authenticated
    using (auth.uid() = user_id);
create policy "atividades_insert" on public.atividades_tcc for insert to authenticated
    with check (
        auth.uid() = user_id
        and exists (select 1 from public.etapas e where e.id = etapa_id and e.user_id = auth.uid())
    );
create policy "atividades_update" on public.atividades_tcc for update to authenticated
    using (auth.uid() = user_id)
    with check (
        auth.uid() = user_id
        and exists (select 1 from public.etapas e where e.id = etapa_id and e.user_id = auth.uid())
    );
create policy "atividades_delete" on public.atividades_tcc for delete to authenticated
    using (auth.uid() = user_id);

-- ---------- 4) PERFIL CRIADO AUTOMATICAMENTE NO CADASTRO -------------
-- Resolve o erro clássico: quando o Supabase exige confirmação de e-mail, o
-- usuário ainda não tem sessão logo após o cadastro e o RLS bloquearia o
-- INSERT em "perfis" feito pelo Python. O gatilho abaixo roda dentro do banco.
create or replace function public.criar_perfil_novo_usuario()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
    v_nome text;
begin
    v_nome := left(btrim(coalesce(new.raw_user_meta_data ->> 'nome', '')), 60);
    if char_length(v_nome) < 2 then
        v_nome := 'Aluno';
    end if;

    insert into public.perfis (user_id, nome, titulo_projeto)
    values (new.id, v_nome, 'Meu Projeto TCC')
    on conflict (user_id) do nothing;

    return new;
exception when others then
    -- nunca impedir o cadastro por causa do perfil (o app cria o perfil no 1º login)
    raise warning 'Falha ao criar perfil: %', sqlerrm;
    return new;
end;
$$;

revoke all on function public.criar_perfil_novo_usuario() from public, anon, authenticated;

drop trigger if exists ao_criar_usuario on auth.users;
create trigger ao_criar_usuario
    after insert on auth.users
    for each row execute function public.criar_perfil_novo_usuario();
